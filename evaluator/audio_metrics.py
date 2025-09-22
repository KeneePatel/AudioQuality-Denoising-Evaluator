import numpy as np
import soundfile as sf
import librosa
from pesq import pesq
from pystoi import stoi
import warnings
import os

def check_pesq_installation():
    """
    Check if PESQ library is properly installed and accessible.
    """
    try:
        import pesq
        # Check if we can access the pesq function
        if hasattr(pesq, 'pesq'):
            return True
        else:
            return False
    except ImportError as e:
        return False
    except Exception as e:
        return False

def check_audio_requirements(audio, name, sample_rate):
    """
    Check if audio meets PESQ requirements.
    """
    # Check length
    min_length = 256  # PESQ minimum
    if len(audio) < min_length:
        return False
    
    # Check sample rate
    if sample_rate not in [8000, 16000]:
        return False
    
    # Check for silence
    if np.max(np.abs(audio)) < 1e-6:
        return False
    
    # Check for valid values
    if np.any(np.isnan(audio)) or np.any(np.isinf(audio)):
        return False
    
    return True

def calculate_snr(clean_signal, noisy_signal):
    """
    Calculate Signal-to-Noise Ratio (SNR) in dB.
    
    Args:
        clean_signal: Clean audio signal
        noisy_signal: Noisy/corrupted audio signal
    
    Returns:
        SNR value in dB
    """
    # Ensure both signals have the same length
    min_length = min(len(clean_signal), len(noisy_signal))
    clean_signal = clean_signal[:min_length]
    noisy_signal = noisy_signal[:min_length]
    
    # Calculate noise (difference between clean and noisy)
    noise = noisy_signal - clean_signal
    
    # Calculate signal and noise power
    signal_power = np.mean(clean_signal ** 2)
    noise_power = np.mean(noise ** 2)
    
    # Avoid division by zero
    if noise_power == 0:
        return float('inf')
    
    # Calculate SNR in dB
    snr_db = 10 * np.log10(signal_power / noise_power)
    return snr_db

def calculate_pesq(reference_audio, degraded_audio, sample_rate=16000):
    """
    Calculate PESQ (Perceptual Evaluation of Speech Quality) score.
    
    Args:
        reference_audio: Reference/clean audio signal
        degraded_audio: Degraded/noisy audio signal
        sample_rate: Sample rate of the audio (default: 16000)
    
    Returns:
        PESQ score or NaN if calculation fails
    """
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pesq_score = pesq(sample_rate, reference_audio, degraded_audio, 'wb')
        return pesq_score
    except Exception as e:
        return float('nan')

def calculate_stoi(reference_audio, degraded_audio, sample_rate=16000):
    """
    Calculate STOI (Short-Time Objective Intelligibility) score.
    
    Args:
        reference_audio: Reference/clean audio signal
        degraded_audio: Degraded/noisy audio signal
        sample_rate: Sample rate of the audio (default: 16000)
    
    Returns:
        STOI score or NaN if calculation fails
    """
    try:
        stoi_score = stoi(reference_audio, degraded_audio, sample_rate, extended=False)
        return stoi_score
    except Exception as e:
        return float('nan')

def calculate_all_metrics(reference_audio, degraded_audio, sample_rate=16000):
    """
    Calculate all audio quality metrics (PESQ, STOI, SNR) for a pair of audio signals.
    
    Args:
        reference_audio: Reference/clean audio signal
        degraded_audio: Degraded/noisy audio signal
        sample_rate: Sample rate of the audio (default: 16000)
    
    Returns:
        dict: Dictionary containing PESQ, STOI, and SNR scores
    """
    # Ensure both signals have the same length
    min_length = min(len(reference_audio), len(degraded_audio))
    ref_audio = reference_audio[:min_length]
    deg_audio = degraded_audio[:min_length]
    
    # Calculate metrics
    pesq_score = calculate_pesq(ref_audio, deg_audio, sample_rate)
    stoi_score = calculate_stoi(ref_audio, deg_audio, sample_rate)
    snr_score = calculate_snr(ref_audio, deg_audio)
    
    return {
        'pesq': pesq_score,
        'stoi': stoi_score,
        'snr_db': snr_score
    }

def load_and_preprocess_audio(file_path, target_sample_rate=16000):
    """
    Load and preprocess audio file for metric calculation.
    
    Args:
        file_path: Path to the audio file
        target_sample_rate: Target sample rate (default: 16000)
    
    Returns:
        tuple: (audio_data, sample_rate)
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")
    
    # Load audio
    audio, sample_rate = sf.read(file_path)
    
    # Convert to mono if stereo
    if len(audio.shape) > 1:
        audio = np.mean(audio, axis=1)
    
    # Resample if necessary
    if sample_rate != target_sample_rate:
        audio = librosa.resample(audio, orig_sr=sample_rate, target_sr=target_sample_rate)
        sample_rate = target_sample_rate
    
    # Data validation and cleaning
    if np.any(np.isnan(audio)) or np.any(np.isinf(audio)):
        audio = np.nan_to_num(audio, nan=0.0, posinf=1.0, neginf=-1.0)
    
    # Normalize audio
    max_val = np.max(np.abs(audio))
    if max_val > 1.0:
        audio = audio / max_val
    
    # Ensure float32 format
    audio = audio.astype(np.float32)
    
    return audio, sample_rate

def compare_audio_files(file1_path, file2_path, sample_rate=16000):
    """
    Compare two audio files and calculate quality metrics.
    
    Args:
        file1_path: Path to the first audio file (reference)
        file2_path: Path to the second audio file (degraded)
        sample_rate: Target sample rate (default: 16000)
    
    Returns:
        dict: Dictionary containing comparison metrics
    """
    # Load and preprocess audio files
    audio1, sr1 = load_and_preprocess_audio(file1_path, sample_rate)
    audio2, sr2 = load_and_preprocess_audio(file2_path, sample_rate)
    
    # Ensure same length
    min_length = min(len(audio1), len(audio2))
    audio1 = audio1[:min_length]
    audio2 = audio2[:min_length]
    
    # Check audio requirements
    check_audio_requirements(audio1, "reference", sample_rate)
    check_audio_requirements(audio2, "degraded", sample_rate)
    
    # Calculate metrics
    metrics = calculate_all_metrics(audio1, audio2, sample_rate)
    
    # Add metadata
    metrics['duration_seconds'] = min_length / sample_rate
    metrics['sample_rate'] = sample_rate
    
    return metrics

def format_metric_value(value, decimals=3):
    """
    Format metric value with NaN handling.
    
    Args:
        value: Metric value
        decimals: Number of decimal places (default: 3)
    
    Returns:
        str: Formatted value or "N/A" for NaN
    """
    if np.isnan(value):
        return "N/A"
    return f"{value:.{decimals}f}"

def print_metrics(metrics, title="Audio Quality Metrics"):
    """
    Print metrics in a formatted way.
    
    Args:
        metrics: Dictionary containing metric values
        title: Title for the output (default: "Audio Quality Metrics")
    """
    print("\n" + "="*50)
    print(title.upper())
    print("="*50)
    
    if 'duration_seconds' in metrics:
        print(f"Duration: {metrics['duration_seconds']:.2f} seconds")
    if 'sample_rate' in metrics:
        print(f"Sample Rate: {metrics['sample_rate']} Hz")
    
    print("-"*50)
    print(f"PESQ Score: {format_metric_value(metrics.get('pesq', float('nan')))}")
    print(f"STOI Score: {format_metric_value(metrics.get('stoi', float('nan')))}")
    print(f"SNR: {format_metric_value(metrics.get('snr_db', float('nan')), 2)} dB")
    print("="*50) 