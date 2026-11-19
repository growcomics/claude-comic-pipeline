#!/usr/bin/env python3
"""On beast: one Qwen-Image-Edit-2511 edit through local ComfyUI.
usage: venv/bin/python spice.py INPUT_NAME PROMPT_FILE MP SEED OUT_PREFIX
INPUT_NAME is a file in ComfyUI/input/. Prints one JSON line: {"secs":..,"file":..}
"""
import json, sys, time, urllib.request

H = "http://127.0.0.1:8188"
inp, pfile, mp, seed, prefix = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
prompt = open(pfile).read().strip()


def post(p, d):
    r = urllib.request.Request(H + p, json.dumps(d).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r))


def get(p):
    return json.load(urllib.request.urlopen(H + p))


wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_edit_2511_fp8_e4m3fn_scaled_lightning_comfyui_4steps_v1.0.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.0}},
    "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "type": "qwen_image", "device": "default"}},
    "4": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "5": {"class_type": "LoadImage", "inputs": {"image": inp}},
    "6": {"class_type": "ImageScaleToTotalPixels", "inputs": {"image": ["5", 0], "upscale_method": "lanczos", "megapixels": mp, "resolution_steps": 1}},
    "7": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["3", 0], "prompt": prompt, "vae": ["4", 0], "image1": ["6", 0]}},
    "8": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["3", 0], "prompt": "", "vae": ["4", 0], "image1": ["6", 0]}},
    "9": {"class_type": "VAEEncode", "inputs": {"pixels": ["6", 0], "vae": ["4", 0]}},
    "10": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "seed": seed, "steps": 4, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "positive": ["7", 0], "negative": ["8", 0], "latent_image": ["9", 0], "denoise": 1.0}},
    "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["4", 0]}},
    "12": {"class_type": "SaveImage", "inputs": {"images": ["11", 0], "filename_prefix": prefix}},
}
t = time.time()
pid = post("/prompt", {"prompt": wf})["prompt_id"]
while True:
    h = get("/history/" + pid)
    if pid in h:
        break
    time.sleep(0.25)
img = h[pid]["outputs"]["12"]["images"][0]
print(json.dumps({"secs": round(time.time() - t, 1), "file": "ComfyUI/output/" + img.get("subfolder", "") + "/" + img["filename"]}), flush=True)
