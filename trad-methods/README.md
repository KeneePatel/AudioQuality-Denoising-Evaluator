# Traditional Audio Denoising Methods

This project implements three traditional audio denoising methods and provides a comprehensive comparison framework. The methods include:

1. **Wavelet Denoising** - Uses wavelet transforms for noise removal
2. **Wiener Filter Denoising** - Adaptive Wiener filtering with frame-by-frame SNR estimation
3. **Spectral Subtraction Denoising** - Spectral subtraction with noise estimation

## Project Structure

```
trad-methods/
├── main.py                          # Main script with all denoising methods
├── requirements.txt                  # Python dependencies
├── README.md                        # This file
├── test/                            # Test audio files
│   ├── clean/                       # Clean audio files
│   └── noisy/                       # Noisy audio files for testing
├── outputs/                         # Generated results (organized by method)
│   ├── wavelet_results/             # Wavelet denoising outputs
│   ├── wiener_results/              # Wiener filter outputs
│   ├── spectral_subtraction_results/ # Spectral subtraction outputs
│   └── method_comparison/           # Overall comparison results
├── wavelet_denoising/               # Wavelet denoising implementation
│   ├── main.py                      # Wavelet denoising functions
│   └── README.md                    # Wavelet method documentation
├── wiener_denoising/                # Wiener filter denoising implementation
│   ├── main.py                      # Wiener filter functions
│   └── README.md                    # Wiener method documentation
└── spectral_subtraction_denoising/  # Spectral subtraction implementation
    └── main.py                      # Spectral subtraction functions
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd trad-methods
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running All Methods

To apply all three denoising methods to all audio files in the test directory:

```bash
python main.py
```

This will:
- Process all `.wav` files in `test/noisy/` directory
- Apply wavelet denoising (standard and adaptive) to each file
- Apply Wiener filter denoising to each file
- Apply spectral subtraction denoising to each file
- Save denoised audio files to organized output directories
- Show progress bar during processing
- Provide batch processing summary

### Output Files

The script generates organized output files in method-specific directories:

**Directory Structure:**
```
outputs/
├── wavelet_standard_results/
│   └── {filename}.wav                   # Standard wavelet denoising
├── wavelet_adaptive_results/
│   └── {filename}.wav                   # Adaptive wavelet denoising
├── wiener_results/
│   └── {filename}.wav                   # Wiener filter denoising
└── spectral_subtraction_results/
    └── {filename}.wav                   # Spectral subtraction denoising
```

**File Naming Convention:**
- Audio files preserve the original filename (no suffixes)
- Example: `p232_001.wav` → `p232_001.wav` (in respective method directories)
- Each method variant has its own organized directory
- Clear separation between standard and adaptive wavelet methods

### Individual Method Usage

You can also use each method individually by importing the specific modules:

```python
# Wavelet denoising
from wavelet_denoising.main import wavelet_denoise, adaptive_wavelet_denoise
import soundfile as sf

audio, sr = sf.read('test/noisy/p232_001.wav')
denoised = wavelet_denoise(audio, sr, wavelet='db4')

# Wiener filter denoising
from wiener_denoising.main import wiener_filter_denoise

original, denoised, sr = wiener_filter_denoise('test/noisy/p232_001.wav')

# Spectral subtraction denoising
from spectral_subtraction_denoising.main import spectral_subtraction_denoise

original, denoised, sr = spectral_subtraction_denoise('test/noisy/p232_001.wav')
```

## Method Details

### 1. Wavelet Denoising

**Theory:** Uses wavelet transforms to decompose the signal into different frequency components, then applies thresholding to remove noise while preserving important signal features.

**Features:**
- Universal thresholding rule
- Adaptive level-dependent thresholding
- Support for 127+ different wavelets
- Automatic decomposition level selection

**Best for:** General purpose denoising, preserving signal features

### 2. Wiener Filter Denoising

**Theory:** Optimal linear filter that minimizes mean square error between desired signal and filtered output using adaptive SNR estimation.

**Features:**
- Frame-by-frame adaptive SNR estimation
- Configurable smoothing factor
- Optimal for stationary noise
- Better performance than spectral subtraction

**Best for:** Stationary noise, optimal linear filtering

### 3. Spectral Subtraction Denoising

**Theory:** Estimates noise spectrum from noise-only segments and subtracts it from the noisy signal spectrum.

**Features:**
- Simple and computationally efficient
- Configurable subtraction factor (α)
- Spectral floor to prevent negative values
- Good for additive noise

**Best for:** Additive noise, computational efficiency

## Performance Metrics

The script calculates SNR (Signal-to-Noise Ratio) improvement for each method:

- **SNR Improvement:** Measures the improvement in signal quality after denoising
- **Visual Comparison:** Time domain, frequency domain, and spectrogram comparisons
- **Method Ranking:** Automatic ranking of methods based on SNR improvement

## Dependencies

- `numpy` - Numerical computing
- `scipy` - Scientific computing
- `librosa` - Audio processing
- `matplotlib` - Plotting and visualization
- `soundfile` - Audio file I/O
- `PyWavelets` - Wavelet transforms
- `tqdm` - Progress bar

## Test Files

The project includes a comprehensive set of test audio files:
- **Clean files:** `test/clean/` - Original clean audio files
- **Noisy files:** `test/noisy/` - Noisy versions for testing

## Contributing

To add new denoising methods:

1. Create a new directory for your method
2. Implement the denoising function with consistent interface
3. Add the method to the main script
4. Update this README with method details

## License

[Add your license information here]

## Citation

If you use this code in your research, please cite:

```bibtex
@software{traditional_audio_denoising,
  title={Traditional Audio Denoising Methods},
  author={Your Name},
  year={2024},
  url={https://github.com/yourusername/trad-methods}
}
``` 