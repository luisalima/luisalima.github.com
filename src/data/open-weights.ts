// Shared numbers for the open-weight posts (Three numbers, Will it fit?).
// Every number has a source; check them again before publishing (models move fast).
// Parameters in billions, memory in GB (10^9 bytes), bandwidth in GB/s.

export interface Model {
  id: string;
  name: string;
  maker: string;
  arch: "dense" | "moe";
  total: number; // billions of parameters
  active: number; // billions used per word (token)
  source: string;
}

export const MODELS: Model[] = [
  { id: "gpt-oss-20b", name: "gpt-oss-20b", maker: "OpenAI", arch: "moe", total: 21, active: 3.6, source: "https://openai.com/index/introducing-gpt-oss/" },
  { id: "gemma-3-27b", name: "Gemma 3 27B", maker: "Google", arch: "dense", total: 27, active: 27, source: "https://huggingface.co/google/gemma-3-27b-it" },
  { id: "gpt-oss-120b", name: "gpt-oss-120b", maker: "OpenAI", arch: "moe", total: 117, active: 5.1, source: "https://openai.com/index/introducing-gpt-oss/" },
  { id: "qwen3-235b", name: "Qwen3-235B-A22B", maker: "Alibaba", arch: "moe", total: 235, active: 22, source: "https://huggingface.co/Qwen/Qwen3-235B-A22B" },
  { id: "deepseek-v3", name: "DeepSeek-V3", maker: "DeepSeek", arch: "moe", total: 671, active: 37, source: "https://huggingface.co/deepseek-ai/DeepSeek-V3" },
  { id: "ergo", name: "Amazon Ergo", maker: "Amazon", arch: "moe", total: 1100, active: 55, source: "https://huggingface.co/Amazon-FMR/Ergo" },
];

export interface Precision { id: string; label: string; bytes: number; note: string }
export const PRECISIONS: Precision[] = [
  { id: "16", label: "16-bit", bytes: 2, note: "the reference" },
  { id: "8", label: "8-bit", bytes: 1, note: "almost identical" },
  { id: "4", label: "4-bit", bytes: 0.5, note: "a small loss, which you measure" },
];

// Memory and bandwidth from vendor spec sheets. Multi-GPU bandwidth is the sum across cards
// (what tensor parallelism can use at best). Keep the list sorted by memory: the figures pick the first that fits.
// single = one card (or one laptop): shown in the "Pick a GPU" figure.
export interface Hardware { id: string; name: string; gb: number; bw: number; source: string; single?: boolean }
export const HARDWARE: Hardware[] = [
  { id: "4090", name: "RTX 4090", gb: 24, bw: 1008, single: true, source: "https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4090/" },
  { id: "h100", name: "1 × H100", gb: 80, bw: 3350, single: true, source: "https://www.nvidia.com/en-us/data-center/h100/" },
  { id: "m4max", name: "MacBook Pro, M4 Max", gb: 128, bw: 546, single: true, source: "https://www.apple.com/macbook-pro/specs/" },
  { id: "h200", name: "1 × H200", gb: 141, bw: 4800, single: true, source: "https://www.nvidia.com/en-us/data-center/h200/" },
  // B200: NVIDIA's DGX B200 page lists 1,440 GB and 64 TB/s for 8 GPUs, so 180 GB and 8 TB/s each (some sources say 192 GB raw).
  { id: "b200", name: "1 × B200", gb: 180, bw: 8000, single: true, source: "https://www.nvidia.com/en-gb/data-center/dgx-b200/" },
  { id: "mi300x", name: "1 × AMD MI300X", gb: 192, bw: 5300, single: true, source: "https://www.amd.com/en/products/accelerators/instinct/mi300.html" },
  { id: "mi325x", name: "1 × AMD MI325X", gb: 256, bw: 6000, single: true, source: "https://www.amd.com/content/dam/amd/en/documents/instinct-tech-docs/product-briefs/instinct-mi325x-datasheet.pdf" },
  { id: "mi355x", name: "1 × AMD MI355X", gb: 288, bw: 8000, single: true, source: "https://www.amd.com/en/products/accelerators/instinct/mi350/mi355x.html" },
  { id: "8h100", name: "8 × H100", gb: 640, bw: 26800, source: "https://www.nvidia.com/en-us/data-center/h100/" },
  { id: "8h200", name: "8 × H200", gb: 1128, bw: 38400, source: "https://www.nvidia.com/en-us/data-center/h200/" },
];

// Ergo's real downloads, from the Hugging Face model card (checked on the card itself 2026-12-14:
// 1.1T total / 55B active, MXFP4 626 GB, MXFP8 1.17 TB, BF16 2.22 TB; API safetensors total 1,105,550,933,760 params).
// For post 2 (KV cache): config.json has 64 layers, 8 KV heads, head_dim 128, global attention every 4th layer
// (the others use a sliding window), so its KV cache grows much slower than a plain 64-layer model's.
export const ERGO_FILES = [
  { label: "BF16 (16-bit)", gb: 2220, bits: 16 },
  { label: "MXFP8 (8-bit)", gb: 1170, bits: 8 },
  { label: "MXFP4 (4-bit)", gb: 626, bits: 4 },
];

// KV cache worked example: Llama 3.1 70B (config.json: 80 layers, 8 KV heads, head_dim 128).
export const KV_EXAMPLE = { name: "Llama 3.1 70B", layers: 80, kvHeads: 8, headDim: 128, source: "https://huggingface.co/meta-llama/Llama-3.1-70B-Instruct/blob/main/config.json" };

export const weightsGB = (billions: number, bytes: number) => billions * bytes;
// Bytes per token for the KV cache: 2 (K and V) × layers × kv heads × head dim × bytes per value.
export const kvBytesPerToken = (k: typeof KV_EXAMPLE, bytes = 2) => 2 * k.layers * k.kvHeads * k.headDim * bytes;
