# Wavelet Denoising Method

This module implements audio denoising using wavelet transforms. Wavelet denoising is particularly effective for removing noise while preserving important signal features.

## Features

- **Standard Wavelet Denoising**: Uses universal thresholding rule
- **Adaptive Wavelet Denoising**: Level-dependent thresholding for better performance
- **Multiple Wavelet Types**: Support for 127+ different wavelets
- **Automatic Level Selection**: Determines optimal decomposition depth
- **Visualization Tools**: Compare original vs denoised signals
- **Performance Metrics**: SNR calculation for quality assessment

## Functions

### `wavelet_denoise(audio_data, sample_rate, wavelet='db4', level=None, threshold_mode='soft')`
Standard wavelet denoising with universal thresholding.

**Parameters:**
- `audio_data`: Input audio signal (1D numpy array)
- `sample_rate`: Sampling rate of the audio
- `wavelet`: Wavelet type (default: 'db4' - Daubechies 4)
- `level`: Decomposition level (auto-determined if None)
- `threshold_mode`: 'soft' or 'hard' thresholding

**Returns:** Denoised audio signal

### `adaptive_wavelet_denoise(audio_data, sample_rate, wavelet='db4', level=None)`
Advanced adaptive denoising with level-dependent thresholding.

### `process_audio_file(input_path, output_path, method='standard', **kwargs)`
Process audio files directly with denoising.

### `compare_audio_signals(original, denoised, sample_rate, title)`
Create comparison plots of original vs denoised signals.

### `calculate_snr(original, denoised)`
Calculate Signal-to-Noise Ratio improvement.

### `list_available_wavelets()`
List all available wavelets in PyWavelets.

### `get_max_decomposition_level(signal_length, wavelet='db4')`
Get maximum possible decomposition level for a signal.

## Usage Examples

```python
import soundfile as sf
from main import wavelet_denoise, process_audio_file

# Load audio
audio, sr = sf.read('noisy_audio.wav')

# Apply denoising
denoised = wavelet_denoise(audio, sr, wavelet='sym8', level=5)

# Save result
sf.write('denoised_audio.wav', denoised, sr)

# Or process files directly
process_audio_file('input.wav', 'output.wav', method='adaptive')
```

## Wavelet Types

Common wavelet families:
- **Daubechies (db)**: Good for general purpose denoising
- **Symlets (sym)**: Symmetric wavelets, good for audio
- **Coiflets (coif)**: Smooth wavelets
- **Biorthogonal (bior)**: Good for preserving signal features

## Dependencies

- numpy
- PyWavelets
- soundfile
- matplotlib
- scipy

## Installation

```bash
pip install -r ../requirements.txt
```

## How It Works

1. **Decomposition**: Signal is decomposed into wavelet coefficients at multiple scales
2. **Thresholding**: Small coefficients (likely noise) are removed using thresholding
3. **Reconstruction**: Signal is reconstructed from the filtered coefficients

The method preserves important signal features while removing noise, making it particularly effective for audio denoising. 