import numpy as np
import pywt
import soundfile as sf
import matplotlib.pyplot as plt
import os


def list_available_wavelets():
    """
    List all available wavelets in PyWavelets.
    
    Returns:
    --------
    list
        List of available wavelet names
    """
    return pywt.wavelist()


def get_max_decomposition_level(signal_length, wavelet='db4'):
    """
    Get the maximum possible decomposition level for a signal.
    
    Parameters:
    -----------
    signal_length : int
        Length of the signal
    wavelet : str, optional
        Wavelet name (default: 'db4')
    
    Returns:
    --------
    int
        Maximum decomposition level
    """
    return pywt.dwt_max_level(signal_length, pywt.Wavelet(wavelet).dec_len)


def wavelet_denoise(audio_data, sample_rate, wavelet='db4', level=None, threshold_mode='soft'):
    """
    Denoise audio using wavelet transform.
    
    Parameters:
    -----------
    audio_data : numpy.ndarray
        Input audio signal (1D array)
    sample_rate : int
        Sampling rate of the audio
    wavelet : str, optional
        Wavelet type to use (default: 'db4')
    level : int, optional
        Decomposition level. If None, will be automatically determined
    threshold_mode : str, optional
        Thresholding mode: 'soft' or 'hard' (default: 'soft')
    
    Returns:
    --------
    numpy.ndarray
        Denoised audio signal
    """
    
    # Ensure audio_data is 1D
    if audio_data.ndim > 1:
        audio_data = audio_data.flatten()
    
    # Determine decomposition level if not specified
    if level is None:
        level = min(8, int(np.log2(len(audio_data))) - 1)
        level = max(1, level)  # At least level 1
    
    # Perform wavelet decomposition
    coeffs = pywt.wavedec(audio_data, wavelet, level=level)
    
    # Calculate threshold using universal threshold rule
    sigma = np.median(np.abs(coeffs[-1])) / 0.6745
    threshold = sigma * np.sqrt(2 * np.log(len(audio_data)))
    
    # Apply thresholding to detail coefficients
    for i in range(1, len(coeffs)):
        if threshold_mode == 'soft':
            # Soft thresholding
            coeffs[i] = np.sign(coeffs[i]) * np.maximum(np.abs(coeffs[i]) - threshold, 0)
        else:
            # Hard thresholding
            coeffs[i] = coeffs[i] * (np.abs(coeffs[i]) > threshold)
    
    # Reconstruct the signal
    denoised_audio = pywt.waverec(coeffs, wavelet)
    
    # Ensure the output has the same length as input
    if len(denoised_audio) > len(audio_data):
        denoised_audio = denoised_audio[:len(audio_data)]
    elif len(denoised_audio) < len(audio_data):
        # Pad with zeros if reconstruction is shorter
        padding = np.zeros(len(audio_data) - len(denoised_audio))
        denoised_audio = np.concatenate([denoised_audio, padding])
    
    return denoised_audio


def adaptive_wavelet_denoise(audio_data, sample_rate, wavelet='db4', level=None):
    """
    Adaptive wavelet denoising with multiple thresholding strategies.
    
    Parameters:
    -----------
    audio_data : numpy.ndarray
        Input audio signal
    sample_rate : int
        Sampling rate of the audio
    wavelet : str, optional
        Wavelet type to use
    level : int, optional
        Decomposition level
    
    Returns:
    --------
    numpy.ndarray
        Denoised audio signal
    """
    
    # Ensure audio_data is 1D
    if audio_data.ndim > 1:
        audio_data = audio_data.flatten()
    
    # Determine decomposition level if not specified
    if level is None:
        level = min(8, int(np.log2(len(audio_data))) - 1)
        level = max(1, level)
    
    # Perform wavelet decomposition
    coeffs = pywt.wavedec(audio_data, wavelet, level=level)
    
    # Adaptive thresholding for each level
    for i in range(1, len(coeffs)):
        # Calculate noise level for this decomposition level
        detail_coeffs = coeffs[i]
        sigma = np.median(np.abs(detail_coeffs)) / 0.6745
        
        # Adaptive threshold based on level
        level_factor = 1.0 / (2 ** (i - 1))  # Higher levels get lower thresholds
        threshold = sigma * np.sqrt(2 * np.log(len(detail_coeffs))) * level_factor
        
        # Soft thresholding
        coeffs[i] = np.sign(detail_coeffs) * np.maximum(np.abs(detail_coeffs) - threshold, 0)
    
    # Reconstruct the signal
    denoised_audio = pywt.waverec(coeffs, wavelet)
    
    # Ensure the output has the same length as input
    if len(denoised_audio) > len(audio_data):
        denoised_audio = denoised_audio[:len(audio_data)]
    elif len(denoised_audio) < len(audio_data):
        padding = np.zeros(len(audio_data) - len(denoised_audio))
        denoised_audio = np.concatenate([denoised_audio, padding])
    
    return denoised_audio


def process_audio_file(input_path, output_path, method='standard', **kwargs):
    """
    Process an audio file with wavelet denoising.
    
    Parameters:
    -----------
    input_path : str
        Path to input audio file
    output_path : str
        Path to save denoised audio file
    method : str, optional
        Denoising method: 'standard' or 'adaptive' (default: 'standard')
    **kwargs : dict
        Additional parameters for the denoising function
    """
    
    # Load audio file
    audio_data, sample_rate = sf.read(input_path)
    
    # Apply denoising
    if method == 'adaptive':
        denoised_audio = adaptive_wavelet_denoise(audio_data, sample_rate, **kwargs)
    else:
        denoised_audio = wavelet_denoise(audio_data, sample_rate, **kwargs)
    
    # Save denoised audio
    sf.write(output_path, denoised_audio, sample_rate)
    
    print(f"Denoised audio saved to: {output_path}")
    
    return denoised_audio, sample_rate


def compare_audio_signals(original, denoised, sample_rate, title="Wavelet Denoising Comparison"):
    """
    Plot and compare original vs denoised audio signals.
    
    Parameters:
    -----------
    original : numpy.ndarray
        Original audio signal
    denoised : numpy.ndarray
        Denoised audio signal
    sample_rate : int
        Sampling rate
    title : str, optional
        Plot title
    """
    
    # Create time axis
    time = np.arange(len(original)) / sample_rate
    
    # Create subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle(title, fontsize=16)
    
    # Plot waveforms
    axes[0, 0].plot(time, original, 'b-', alpha=0.7, label='Original')
    axes[0, 0].set_title('Original Signal')
    axes[0, 0].set_xlabel('Time (s)')
    axes[0, 0].set_ylabel('Amplitude')
    axes[0, 0].legend()
    axes[0, 0].grid(True)
    
    axes[0, 1].plot(time, denoised, 'r-', alpha=0.7, label='Denoised')
    axes[0, 1].set_title('Denoised Signal')
    axes[0, 1].set_xlabel('Time (s)')
    axes[0, 1].set_ylabel('Amplitude')
    axes[0, 1].legend()
    axes[0, 1].grid(True)
    
    # Plot spectrograms
    axes[1, 0].specgram(original, Fs=sample_rate, cmap='viridis')
    axes[1, 0].set_title('Original Signal Spectrogram')
    axes[1, 0].set_xlabel('Time (s)')
    axes[1, 0].set_ylabel('Frequency (Hz)')
    
    axes[1, 1].specgram(denoised, Fs=sample_rate, cmap='viridis')
    axes[1, 1].set_title('Denoised Signal Spectrogram')
    axes[1, 1].set_xlabel('Time (s)')
    axes[1, 1].set_ylabel('Frequency (Hz)')
    
    plt.tight_layout()
    plt.show()


def calculate_snr(original, denoised):
    """
    Calculate Signal-to-Noise Ratio improvement.
    
    Parameters:
    -----------
    original : numpy.ndarray
        Original signal
    denoised : numpy.ndarray
        Denoised signal
    
    Returns:
    --------
    float
        SNR improvement in dB
    """
    
    # Calculate noise (difference between original and denoised)
    noise = original - denoised
    
    # Calculate SNR
    signal_power = np.mean(original ** 2)
    noise_power = np.mean(noise ** 2)
    
    if noise_power == 0:
        return float('inf')
    
    snr = 10 * np.log10(signal_power / noise_power)
    return snr


# Example usage and testing
if __name__ == "__main__":
    # Show available wavelets
    print("Available wavelets:")
    wavelets = list_available_wavelets()
    print(f"  Total: {len(wavelets)} wavelets")
    print(f"  Examples: {wavelets[:10]}")
    print()
    
    # Example: Process a test file
    test_input = "../test/noisy/p232_001.wav"
    test_output = "denoised_p232_001.wav"
    
    if os.path.exists(test_input):
        print("Processing test audio file...")
        
        # Load original audio
        original_audio, sample_rate = sf.read(test_input)
        
        # Get max decomposition level
        max_level = get_max_decomposition_level(len(original_audio), 'db4')
        print(f"Signal length: {len(original_audio)}")
        print(f"Maximum decomposition level: {max_level}")
        
        # Apply wavelet denoising
        denoised_audio = wavelet_denoise(original_audio, sample_rate, 
                                       wavelet='db4', level=4, threshold_mode='soft')
        
        # Save denoised audio
        sf.write(test_output, denoised_audio, sample_rate)
        
        # Calculate SNR improvement
        snr_improvement = calculate_snr(original_audio, denoised_audio)
        print(f"SNR improvement: {snr_improvement:.2f} dB")
        
        # Compare signals
        compare_audio_signals(original_audio, denoised_audio, sample_rate)
        
        print(f"Denoised audio saved to: {test_output}")
    else:
        print(f"Test file {test_input} not found. Please ensure the file exists.")
        print("You can use this function with any audio file:")
        print("process_audio_file('input.wav', 'output.wav', method='standard')")
