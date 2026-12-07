# Deploying CellGemma and regenerating a prediction

Everything below was measured on the machine that produced this deposit (Windows 11 + WSL2
Ubuntu 24.04, one RTX 5090 Laptop GPU with 24 GB, conda environment `cellgemma`). Numbers in
italics are from that machine's logs, not estimates.

## 1. What you are downloading

`google/cellgemma-e4b` on Hugging Face, 15 GB in total:

| File | Size | Role |
|---|---|---|
| `model-00001..00003-of-00003.safetensors` | 4.95 / 6.07 / 4.44 GB | Gemma 4 E4B weights, 4.5B effective parameters |
| `controls_sample.json` | 65 MB | released cell sentences; `k562` and `tahoe` (A549) entries, 100 baseline cells each |
| `kg_sentences.json` | 30 MB | per-gene STRING interaction blocks and descriptions used in the prompt |
| `decoders/<dataset>/mean_delta_global.json` | small | the per-dataset mean shift Δ̄ |
| `config.json`, `generation_config.json`, `chat_template.jinja`, `special_tokens_map.json` | tiny | tokenizer and generation defaults |

The repository is public and ships under the model's own licence; cite Google DeepMind for it.
This deposit does not redistribute any of these files.

## 2. Hardware

- **GPU with at least 17 GB of VRAM.** *Weights occupy 15.46 GB; peak during a 256-token
  generation was 16.16 GB.* A 16 GB card is marginal once the KV cache grows.
- Loading takes *14.1 s* from local disk.
- Throughput is *7.9 tokens/s* for a 4,128-token prompt. A 512-token prediction therefore takes
  *about 35 s*, which is what the eight-source rerun in `src/generation/cellgemma_empty_greedy.py`
  costs per condition.
- No CPU-only path is practical: the same generation would take hours.

## 3. Software

Tested combination: **Python 3.12.16, torch 2.11.0+cu128, transformers 5.25.0**.

```bash
conda create -n cellgemma python=3.12 -y
conda activate cellgemma
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install "transformers>=4.45" numpy
```

`transformers` 5.x loads this model through `trust_remote_code=True`; the scripts in
`src/generation/` pass `use_kernels=False` and `attn_implementation="sdpa"`, which is the setting
that ran without errors here.

## 4. Download

```bash
huggingface-cli download google/cellgemma-e4b --local-dir ~/models/cellgemma-e4b
```

From mainland China the direct endpoint is often slow or blocked; use the mirror and retry:

```bash
export HF_ENDPOINT=https://hf-mirror.com
huggingface-cli download google/cellgemma-e4b --local-dir ~/models/cellgemma-e4b
```

*The mirror returned `429 Too Many Requests` on the first attempts; resuming the same command
until the tree is complete worked.* Verify before running anything: the directory should hold
three `.safetensors` shards, `controls_sample.json`, `kg_sentences.json` and `decoders/`.

## 5. Point the scripts at the model

```bash
export CELLGEMMA_DIR=~/models/cellgemma-e4b        # default is /home/yang/models/cellgemma-e4b
export CELLGEMMA_SRC=/path/to/data/sources          # default is data/sources inside this deposit
```

## 6. Smoke test

```python
import os, torch
from transformers import AutoModelForCausalLM, AutoTokenizer

d = os.environ["CELLGEMMA_DIR"]
tok = AutoTokenizer.from_pretrained(d)
model = AutoModelForCausalLM.from_pretrained(
    d, device_map="auto", dtype=torch.bfloat16, trust_remote_code=True,
    use_kernels=False, attn_implementation="sdpa").eval()

prompt = "Infer the transcriptional shifts in the single-cell sample, using Source: as a " \
         "reference, upon perturbation of the given target gene under the defined conditions. " \
         "You are given the mean global prediction in Mean Global prediction: and you need to " \
         "predict the residual from that mean to the true final expression." \
         "\n\nCell name: A549\n\nSource: " + " ".join(genes[:1000]) + \
         "\n\nMean Global prediction: " + " ".join(genes[:1000]) + "\nTarget: "

inputs = tok("<bos><|turn>user\n" + prompt + "<turn|>\n<|turn>model\n",
             return_tensors="pt", add_special_tokens=False).to(model.device)
with torch.no_grad():
    out = model.generate(**inputs, max_new_tokens=256, do_sample=False, num_beams=1,
                         pad_token_id=tok.pad_token_id,
                         eos_token_id=[tok.eos_token_id, tok.convert_tokens_to_ids("<turn|>")])
print(tok.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[:300])
```

A working deployment prints gene tokens prefixed with `+` (up) and `-` (down). *The reference run
returned 64 up and 64 down symbols for a 256-token generation.*

## 7. Regenerate one of the deposited dumps

```bash
cd src/generation
python cellgemma_empty_greedy.py --tokens 512 --out ../../data/dumps/_empty_greedy_8sources.txt
```

Each script writes a block per condition (`### <name>` / `UP: …` / `DOWN: …`). The deposited
copies carry a header recording protocol and a body hash; `src/analysis/build_dumps_manifest.py`
re-checks that hash against the file.

## 8. Pitfalls found the hard way

- **The prompt template is fixed.** `"<bos><|turn>user\n" + prompt + "<turn|>\n<|turn>model\n"`.
  Changing it, or using `apply_chat_template`, changes the output distribution.
- **The empty prompt is defined by deletion.** Keep the instruction, cell name, source sentence
  and mean-global field; delete only the perturbation block. That is what Section 3.4b describes.
- **Only `k562` and `tahoe` (A549) are registered** in `controls_sample.json`. Any other cell line
  needs a source sentence you construct yourself (`data/sources/*_source.json` shows the format)
  and a matching decoder under `decoders/`.
- **The sampler's random stream advances across genes in a batch.** Call
  `torch.manual_seed(seed)` immediately before every generation, or a gene's output depends on its
  position in the batch.
- **Greedy decoding is exactly reproducible; sampling is not.** Use greedy where repeatability is
  the measurement, and say which decoder each number came from.
- The model has no chat or thinking mode; it answers only in the `+GENE / -GENE` form.
