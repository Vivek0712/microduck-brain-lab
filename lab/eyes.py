"""The duck's eyes: frames in, numbers out. V-JEPA 2 Large, then the brain part of TRIBE v2 mini. Both are Meta's and unchanged."""
import importlib.util, json, pathlib
import numpy as np, torch, yaml

MODELS = pathlib.Path(__file__).resolve().parent.parent / "models"
DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
MEAN, STD = (.485, .456, .406), (.229, .224, .225)


class Eyes:
    """look(frames) -> 1,024 numbers from the last 4 s of video, prepared the way TRIBE's own extractor does it."""

    def __init__(self, device=DEVICE, half=True):
        from transformers import VJEPA2Model
        self.device, self.type = device, torch.float16 if half and device != "cpu" else torch.float32
        self.net = VJEPA2Model.from_pretrained(MODELS / "vjepa2-l", torch_dtype=self.type, attn_implementation="sdpa").eval().to(device)
        p = json.loads((MODELS / "vjepa2-l/video_preprocessor_config.json").read_text())
        self.short, self.crop = p["size"]["shortest_edge"], p["crop_size"]["height"]

    def prepare(self, clips):
        """uint8 clips [B, T, H, W, 3] -> normalized [B, T, 3, crop, crop]: short side resized, centre cropped."""
        x = torch.as_tensor(np.asarray(clips)).to(self.device).permute(0, 1, 4, 2, 3)
        b, t, c, h, w = x.shape
        s = self.short / min(h, w)
        x = torch.nn.functional.interpolate(x.reshape(b * t, c, h, w).float(), (round(h * s), round(w * s)), mode="bilinear", antialias=self.device != "mps", align_corners=False)
        top, left = (x.shape[-2] - self.crop) // 2, (x.shape[-1] - self.crop) // 2
        x = x[..., top:top + self.crop, left:left + self.crop].clamp(0, 255) / 255
        m, d = (torch.tensor(v, device=self.device).view(3, 1, 1) for v in (MEAN, STD))
        return ((x - m) / d).view(b, t, c, self.crop, self.crop).to(self.type)

    @torch.inference_mode()
    def look(self, clips):
        states = self.net(pixel_values_videos=self.prepare(clips), skip_predictor=True, output_hidden_states=True).hidden_states
        return states[int(2 / 3 * (len(states) - 1))].float().mean(1).cpu().numpy()


class Brain:
    """think(seen) -> TRIBE's inner state after the last look. `random=True` keeps the shape and throws away what it learned."""

    def __init__(self, device=DEVICE, random=False, seed=0):
        spec = importlib.util.spec_from_file_location("tribe_model", MODELS / "tribev2-code/model.py")
        code = importlib.util.module_from_spec(spec); spec.loader.exec_module(code)
        text = (MODELS / "tribev2-mini/config.yaml").read_text().split("\nbrain_model_config:\n")[1].split("\nloss:")[0]
        c = yaml.safe_load(text); c["subject_layers"].update(average_subjects=True, n_subjects=0)     # the averaged person, as in Meta's own loader
        saved = torch.load(MODELS / "tribev2-mini/best.ckpt", map_location="cpu", weights_only=True, mmap=True)
        torch.manual_seed(seed)
        self.net = code.FmriEncoder(**c).build(**saved["model_build_args"])
        if not random:
            self.net.load_state_dict({k.removeprefix("model."): v for k, v in saved["state_dict"].items()}, strict=True)
        self.net.eval().to(device); self.device = device

    @torch.inference_mode()
    def think(self, seen, cortex=False):
        """seen: [B, T, 1024], one row per half second. Returns [B, 1152], and the 20,484 cortex points if asked."""
        n, x = self.net, torch.as_tensor(np.asarray(seen), dtype=torch.float32, device=self.device)
        video = n.projectors["video"](x); none = torch.zeros_like(video)
        parts = [video if k == "video" else none for k in n.feature_dims]
        h = n.transformer_forward(torch.cat(parts, -1))
        if not cortex:
            return h[:, -1].cpu().numpy()
        out = n.predictor(n.low_rank_head(h).transpose(1, 2), torch.zeros(len(x), dtype=torch.long, device=self.device))
        return h[:, -1].cpu().numpy(), out[..., -1].cpu().numpy()
