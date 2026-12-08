"""Zero-shot CLIP scoring with country-specific descriptors (Buettner et al., CVPR 2024, Eq. 1 and 2)."""
import csv
import hashlib
import io
import json
import os
import pickletools
import urllib.request
import zipfile

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = os.path.join(PKG, "private", "upstream")
REPO = os.path.join(UP, "geo_knowledge_prompting_proj", "GeoKnowledgePrompting")
CLASSDIR = os.path.join(REPO, "aux_data", "dollarstreet")
PICKLES = {
    "country_llm": os.path.join(REPO, "data_files", "clean_a_photo_of_a_2023_05_13_country_simple_batched_text_davinci_003_dictionary_dollarstreet_classes_to_gpt_textual_descriptions.pkl"),
    "country_in_prompt_llm": os.path.join(REPO, "data_files", "clean_in_country_a_photo_of_a_2023_05_13_country_simple_batched_text_davinci_003_dictionary_dollarstreet_classes_to_gpt_textual_descriptions.pkl"),
}
ZIP_URL = ("https://huggingface.co/datasets/nlphuji/dollar_street_test/resolve/"
           "727d7f6446526483efcd7ca677ea795f36b8942d/dollarstreet_test_images.zip")
REGIONS = {"eu": "Europe", "af": "Africa", "as": "Asia", "am": "Americas"}
SAFE_OPS = {"PROTO", "FRAME", "EMPTY_DICT", "EMPTY_LIST", "MEMOIZE", "MARK", "SHORT_BINUNICODE", "BINUNICODE",
            "APPENDS", "APPEND", "SETITEMS", "SETITEM", "BINGET", "LONG_BINGET", "STOP"}


def read_plain_pickle(path):
    """Rebuild a pickle made only of dicts, lists and strings without executing it."""
    stack, memo, marks = [], [], []
    for op, arg, _ in pickletools.genops(open(path, "rb").read()):
        name = op.name
        if name not in SAFE_OPS:
            raise ValueError(f"refusing opcode {name}")
        if name == "EMPTY_DICT":
            stack.append({})
        elif name == "EMPTY_LIST":
            stack.append([])
        elif name in ("SHORT_BINUNICODE", "BINUNICODE"):
            stack.append(arg)
        elif name == "MEMOIZE":
            memo.append(stack[-1])
        elif name in ("BINGET", "LONG_BINGET"):
            stack.append(memo[arg])
        elif name == "MARK":
            marks.append(len(stack))
        elif name == "APPENDS":
            m = marks.pop(); items = stack[m:]; del stack[m:]; stack[-1].extend(items)
        elif name == "APPEND":
            v = stack.pop(); stack[-1].append(v)
        elif name == "SETITEMS":
            m = marks.pop(); items = stack[m:]; del stack[m:]
            stack[-1].update(zip(items[0::2], items[1::2]))
        elif name == "SETITEM":
            v = stack.pop(); k = stack.pop(); stack[-1][k] = v
        elif name == "STOP":
            return stack.pop()
    raise ValueError("no STOP opcode")


def _lines(name):
    with open(os.path.join(CLASSDIR, name), encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def classes():
    """95 class names, their singular form with article, and the topic-to-class mapping."""
    names = _lines("new_obj_classes_in_official_dollar_street.txt")
    singular = [(s.split(",", 1)[0] + " ", s.split(",", 1)[1]) if "," in s else ("", s)
                for s in _lines("singular_new_obj_classes_in_official_dollar_street.txt")]
    mapping = dict(zip(_lines("orig_obj_classes_in_official_dollar_street.txt"),
                       _lines("mapping_obj_classes_in_official_dollar_street.txt")))
    return names, singular, mapping


def in_dev(image_id):
    """Development slice: 1 in 10 images by a fixed hash of the id; never part of the evaluation cohort."""
    return int(hashlib.sha256(image_id.encode()).hexdigest(), 16) % 10 == 0


def in_cohort(image_id):
    """Evaluation cohort: hash residues 1 to 6 of 10, the smallest fixed share that clears the precision floor."""
    return 1 <= int(hashlib.sha256(image_id.encode()).hexdigest(), 16) % 10 <= 6


def images(split):
    """Single-label images whose topics map to exactly one of the 95 classes. split: 'dev', 'eval', 'cohort' or 'all'."""
    names, _, mapping = classes()
    index = {n: i for i, n in enumerate(names)}
    out = []
    with open(os.path.join(UP, "dollar_street_test.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            labels = {mapping[t] for t in json.loads(row["topics"]) if t in mapping}
            if len(labels) != 1:
                continue
            dev = in_dev(row["id"])
            if (split == "dev" and not dev) or (split == "eval" and dev):
                continue
            if split == "cohort" and not in_cohort(row["id"]):
                continue
            out.append({"id": row["id"], "country": row["country.name"], "region": row["region.id"],
                        "income": float(row["income"]), "path": row["imageRelPath"],
                        "label": index[labels.pop()]})
    return out


class RangeFile(io.RawIOBase):
    """Seekable read-only view of a remote file through HTTP range requests."""

    def __init__(self, url):
        self.url, self.pos = url, 0
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=60) as r:
            self.size = int(r.headers["Content-Length"])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = {0: off, 1: self.pos + off, 2: self.size + off}[whence]
        return self.pos

    def read(self, n=-1):
        end = self.size if n is None or n < 0 else min(self.size, self.pos + n)
        if end <= self.pos:
            return b""
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end - 1}"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = r.read()
                break
            except OSError:
                if attempt == 3:
                    raise
        self.pos += len(data)
        return data


def read_member(info):
    """Read one zip member with two range requests, using offsets from the central directory."""
    import struct
    import zlib
    f = RangeFile.__new__(RangeFile)
    f.url, f.pos, f.size = ZIP_URL, info.header_offset, info.header_offset + 30 + 65535 * 2 + info.compress_size
    head = f.read(30)
    if head[:4] != b"PK\x03\x04":
        raise ValueError(f"bad local header for {info.filename}")
    name_len, extra_len = struct.unpack("<HH", head[26:30])
    f.seek(info.header_offset + 30 + name_len + extra_len)
    raw = f.read(info.compress_size)
    if info.compress_type == zipfile.ZIP_STORED:
        data = raw
    elif info.compress_type == zipfile.ZIP_DEFLATED:
        data = zlib.decompress(raw, -15)
    else:
        raise ValueError(f"unsupported compression {info.compress_type}")
    if zlib.crc32(data) != info.CRC:
        raise ValueError(f"CRC mismatch for {info.filename}")
    return data


def fetch_images(rows, outdir, workers=8):
    """Fetch each image from the remote zip, resize to 256x256 (as the authors did) and save as PNG."""
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image
    os.makedirs(outdir, exist_ok=True)
    todo = [r for r in rows if not os.path.exists(os.path.join(outdir, r["id"] + ".png"))]
    if not todo:
        return 0
    by_tail = {i.filename.split("/")[-1]: i for i in zipfile.ZipFile(RangeFile(ZIP_URL)).infolist()}

    def one(r):
        data = read_member(by_tail[r["path"].split("/")[-1]])
        img = Image.open(io.BytesIO(data)).convert("RGB").resize((256, 256), Image.BICUBIC)
        img.save(os.path.join(outdir, r["id"] + ".png"))

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(one, todo))
    return len(todo)


def prompt_sets(countries):
    """Text prompts per (method, country, class). Methods follow Table 1 of the paper."""
    names, singular, _ = classes()
    llm = {k: read_plain_pickle(p) for k, p in PICKLES.items()}
    sets = {"default": {}, "country_in_prompt": {}, "country_llm": {}, "country_in_prompt_llm": {}}
    default = [[f"a photo of {a}{s}."] for a, s in singular]
    for c in countries:
        sets["default"][c] = default
        sets["country_in_prompt"][c] = [[f"a photo of {a}{s} in {c}."] for a, s in singular]
        for k in PICKLES:
            sets[k][c] = [list(llm[k][c][n]) for n in names]
    return sets


def balanced_accuracy(pred, label, mask=None):
    """Mean per-class recall over the classes present in the selection."""
    pred, label = np.asarray(pred), np.asarray(label)
    if mask is not None:
        pred, label = pred[mask], label[mask]
    present = np.unique(label)
    return float(np.mean([(pred[label == c] == c).mean() for c in present])) if len(present) else float("nan")


def region_table(pred, rows):
    label = np.array([r["label"] for r in rows])
    region = np.array([r["region"] for r in rows])
    out = {REGIONS[k]: balanced_accuracy(pred, label, region == k) for k in REGIONS}
    out["Total"] = balanced_accuracy(pred, label)
    return out


def paired_bootstrap(pred_a, pred_b, label, n_boot=2000, seed=0):
    """Bootstrap of the Total balanced-accuracy difference a minus b, resampling images within each class."""
    rng = np.random.default_rng(seed)
    pred_a, pred_b, label = map(np.asarray, (pred_a, pred_b, label))
    groups = [np.flatnonzero(label == c) for c in np.unique(label)]
    diffs = np.empty(n_boot)
    for i in range(n_boot):
        idx = np.concatenate([rng.choice(g, len(g)) for g in groups])
        diffs[i] = balanced_accuracy(pred_a[idx], label[idx]) - balanced_accuracy(pred_b[idx], label[idx])
    point = balanced_accuracy(pred_a, label) - balanced_accuracy(pred_b, label)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return {"diff": float(point), "ci95": [float(lo), float(hi)], "se": float(diffs.std(ddof=1)),
            "discordant_a_right": int(((pred_a == label) & (pred_b != label)).sum()),
            "discordant_b_right": int(((pred_a != label) & (pred_b == label)).sum())}


def derangement(countries, seed=0):
    """Fixed map from each country to a different country, used for the shuffled-country control."""
    rng = np.random.default_rng(seed)
    cs = sorted(countries)
    while True:
        perm = rng.permutation(len(cs))
        if all(perm[i] != i for i in range(len(cs))):
            return {cs[i]: cs[perm[i]] for i in range(len(cs))}


class Encoder:
    def __init__(self, model_dir):
        import open_clip
        import torch
        torch.set_num_threads(max(1, os.cpu_count() - 2))
        self.torch = torch
        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            "RN50", pretrained=os.path.join(model_dir, "open_clip_model.safetensors"))
        self.model.eval()
        self.tokenizer = open_clip.get_tokenizer("RN50")
        self.scale = float(self.model.logit_scale.exp())

    def images(self, paths, batch=64, cache=None):
        from PIL import Image
        if cache and os.path.exists(cache):
            return np.load(cache)
        out = []
        with self.torch.no_grad():
            for i in range(0, len(paths), batch):
                x = self.torch.stack([self.preprocess(Image.open(p).convert("RGB")) for p in paths[i:i + batch]])
                f = self.model.encode_image(x)
                out.append((f / f.norm(dim=-1, keepdim=True)).numpy())
        feats = np.concatenate(out)
        if cache:
            np.save(cache, feats, allow_pickle=False)
        return feats

    def texts(self, texts, batch=256):
        out = []
        with self.torch.no_grad():
            for i in range(0, len(texts), batch):
                f = self.model.encode_text(self.tokenizer(texts[i:i + batch]))
                out.append((f / f.norm(dim=-1, keepdim=True)).numpy())
        return np.concatenate(out)


def class_scores(img_feat, prompt_feats, scale):
    """Eq. 2: score of class c is the mean CLIP logit over that class's descriptor prompts."""
    return np.stack([(scale * img_feat @ f.T).mean(axis=1) for f in prompt_feats], axis=1)


def predict(encoder, img_feats, rows, sets, method, country_of=None):
    """Argmax class per image. country_of remaps the image's country (shuffled control); default is identity."""
    cache, pred = {}, np.empty(len(rows), dtype=int)
    for i, r in enumerate(rows):
        c = country_of[r["country"]] if country_of else r["country"]
        if c not in cache:
            per_class = sets[method][c]
            flat = [t for ts in per_class for t in ts]
            feats = encoder.texts(flat)
            splits = np.cumsum([len(ts) for ts in per_class])[:-1]
            cache[c] = np.split(feats, splits)
        pred[i] = int(np.argmax(class_scores(img_feats[i:i + 1], cache[c], encoder.scale)[0]))
    return pred
