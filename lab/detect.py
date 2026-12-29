"""Where is it? Pollen Robotics' own small-object detector for MicroDuck (Apache-2.0), run on the duck's camera frames."""
import numpy as np, onnxruntime
from world import HOME, SIZE


class Detector:
    def __init__(self):
        o = onnxruntime.SessionOptions(); o.intra_op_num_threads = 2; o.log_severity_level = 3
        self.net = onnxruntime.InferenceSession(str(HOME / "models/object_detect.onnx"), o, providers=["CPUExecutionProvider"]); self.name = self.net.get_inputs()[0].name

    def __call__(self, img, least=.25):
        """Best box as (score, x of its middle, y of its bottom, width, height) in frame pixels, or None."""
        from PIL import Image
        x = np.asarray(Image.fromarray(img).resize((320, 320), 2), np.float32).transpose(2, 0, 1)[None] / 255
        out = self.net.run(None, {self.name: x})[0].squeeze()
        out = out if out.shape[0] < out.shape[1] else out.T
        i = int(out[4].argmax())
        if out[4, i] < least: return None
        cx, cy, w, h = out[:4, i] * SIZE / 320
        return float(out[4, i]), float(cx), float(cy + h / 2), float(w), float(h)
