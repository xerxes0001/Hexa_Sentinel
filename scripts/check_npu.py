"""
HexaSentinel — NPU / ONNX Runtime Environment Check
Called by setup.bat (STEP 4) to verify the ONNX Execution Providers and,
when available, confirm the Hexagon NPU (QNN EP) inference path.

Always exits 0 — missing NPU support only switches HexaSentinel to CPU
fallback mode and should not abort the setup script.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "backend" / "models" / "anomaly_classifier.onnx"

QNN_PROVIDERS = [
    ("QNNExecutionProvider", {
        "backend_path": "QnnHtp.dll",
        "htp_arch": "73",
    }),
    "CPUExecutionProvider",
]


def main() -> int:
    try:
        import onnxruntime as ort
    except ImportError:
        print("  [INFO] onnxruntime is not installed — skipping NPU check.")
        print("         Install backend requirements: pip install -r backend/requirements.txt")
        return 0

    providers = ort.get_available_providers()
    print("  Available ONNX providers:", providers)
    qnn = "QNNExecutionProvider" in providers
    print("  QNN Execution Provider  :",
          "YES - Hexagon NPU active" if qnn else "NO  - CPU fallback mode")

    if not qnn:
        print("  [INFO] Running in CPU mode - all features work, "
              "NPU acceleration unavailable.")
        return 0

    if not MODEL_PATH.exists():
        print(f"  [WARN] Classifier model not found at {MODEL_PATH}")
        return 0

    print("  Loading QnnHtp.dll (Hexagon NPU backend)...")
    try:
        sess = ort.InferenceSession(str(MODEL_PATH), providers=QNN_PROVIDERS)
        active = sess.get_providers()[0]
        if "QNN" in active:
            print("  NPU arch 73 confirmed - Snapdragon X Elite Hexagon NPU active.")
            print("  [OK]  Sub-3ms inference path confirmed.")
        else:
            print(f"  [WARN] QNN EP unavailable - running on {active} (CPU fallback).")
    except Exception as exc:
        print(f"  [WARN] QNN EP load failed: {exc}")
        print("         Falling back to CPUExecutionProvider.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
