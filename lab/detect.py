"""Where is it? Pollen Robotics' own small-object detector for MicroDuck (Apache-2.0), run on the duck's camera frames."""
import numpy as np, onnxruntime
from world import HOME, SIZE


class Detector:
    def __init__(self):
        o = onnxruntime.SessionOptions(); o.intra_op_num_threads = 2; o.log_severity_level = 3
        self.net = onnxruntime.InferenceSession(str(HOME / "models/object_detect.onnx"), o, providers=["CPUExecutionProvider"]); self.name = self.net.get_inputs()[0].name

    def __call__(self, img, least=.25, shrink=1):
        """Best box as (score, x of its middle, y of its bottom, width, height) in frame pixels, or None. shrink=3 makes near things look small, which is what the detector knows."""
        from PIL import Image
        n = round(320 / shrink); page = Image.new("RGB", (320, 320), tuple(int(v) for v in np.median(img.reshape(-1, 3), 0))); page.paste(Image.fromarray(img).resize((n, n), 2), ((320 - n) // 2,) * 2)
        x = np.asarray(page, np.float32).transpose(2, 0, 1)[None] / 255
        out = self.net.run(None, {self.name: x})[0].squeeze()
        out = out if out.shape[0] < out.shape[1] else out.T
        i = int(out[4].argmax())
        if out[4, i] < least: return None
        cx, cy, w, h = (out[:4, i] - np.array([(320 - n) // 2] * 2 + [0, 0])) * SIZE / n
        return float(out[4, i]), float(cx), float(cy + h / 2), float(w), float(h)
