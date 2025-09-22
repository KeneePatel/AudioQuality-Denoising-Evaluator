"""
Main Denoising Evaluation Script
Orchestrates the evaluation of denoising performance across multiple audio files and denoising methods.
"""

import os
import argparse
import numpy as np
from audio_metrics import (
    load_and_preprocess_audio, 
    check_audio_requirements, 
    calculate_pesq, 
    calculate_stoi, 
    calculate_snr
)
from evaluation_manager import (
    save_evaluation_results, 
    save_evaluation_history_to_csv, 
    get_evaluation_history,
    clear_evaluation_history
)
from visualization import create_individual_bar_charts, create_comparative_charts
from file_processor import (
    find_common_files, 
    get_file_paths, 
    validate_directories, 
    print_directory_summary,
    get_denoising_methods
)
from audio_saver import save_best_worst_audio_files, print_best_worst_summary, save_improvement_scores_data
from tqdm import tqdm

def evaluate_denoising_performance_silent(clean_file_path: str, corrupted_file_path: str, 
                                        denoised_file_path: str, sample_rate: int = 16000) -> dict:
    """
    Evaluate denoising performance by comparing three audio files.
    
    Args:
        clean_file_path: Path to clean reference audio file
        corrupted_file_path: Path to corrupted audio file
        denoised_file_path: Path to denoised audio file
        sample_rate: Sample rate for audio processing (default: 16000)
    
    Returns:
        Dictionary containing evaluation metrics
    """
    # Validate file existence
    if not os.path.exists(clean_file_path):
        raise FileNotFoundError(f"Clean file not found: {clean_file_path}")
    if not os.path.exists(corrupted_file_path):
        raise FileNotFoundError(f"Corrupted file not found: {corrupted_file_path}")
    if not os.path.exists(denoised_file_path):
        raise FileNotFoundError(f"Denoised file not found: {denoised_file_path}")
    
    try:
        # Load and preprocess audio files using the new module
        clean_audio, clean_sr = load_and_preprocess_audio(clean_file_path, sample_rate)
        corrupted_audio, corrupted_sr = load_and_preprocess_audio(corrupted_file_path, sample_rate)
        denoised_audio, denoised_sr = load_and_preprocess_audio(denoised_file_path, sample_rate)
        
        # Ensure all signals have the same length
        min_length = min(len(clean_audio), len(corrupted_audio), len(denoised_audio))
        clean_audio = clean_audio[:min_length]
        corrupted_audio = corrupted_audio[:min_length]
        denoised_audio = denoised_audio[:min_length]
        
        # Check audio requirements for PESQ
        check_audio_requirements(clean_audio, "clean", sample_rate)
        check_audio_requirements(corrupted_audio, "corrupted", sample_rate)
        check_audio_requirements(denoised_audio, "denoised", sample_rate)
        
        # Calculate metrics for denoised vs clean (how well denoising worked)
        pesq_denoised_vs_clean = calculate_pesq(clean_audio, denoised_audio, sample_rate)
        stoi_denoised_vs_clean = calculate_stoi(clean_audio, denoised_audio, sample_rate)
        snr_denoised_vs_clean = calculate_snr(clean_audio, denoised_audio)
        
        # Calculate metrics for corrupted vs clean (baseline - how bad the corruption was)
        pesq_corrupted_vs_clean = calculate_pesq(clean_audio, corrupted_audio, sample_rate)
        stoi_corrupted_vs_clean = calculate_stoi(clean_audio, corrupted_audio, sample_rate)
        snr_corrupted_vs_clean = calculate_snr(clean_audio, corrupted_audio)
        
        # Calculate metrics for denoised vs corrupted (how much improvement)
        # pesq_denoised_vs_corrupted = calculate_pesq(corrupted_audio, denoised_audio, sample_rate)
        # stoi_denoised_vs_corrupted = calculate_stoi(corrupted_audio, denoised_audio, sample_rate)
        # snr_denoised_vs_corrupted = calculate_snr(corrupted_audio, denoised_audio)
        
        # Improvement based on denoised vs corrupted comparison
        pesq_improvement = pesq_denoised_vs_clean - pesq_corrupted_vs_clean
        stoi_improvement = stoi_denoised_vs_clean - stoi_corrupted_vs_clean
        snr_improvement = snr_denoised_vs_clean - snr_corrupted_vs_clean 
        
        # Prepare results
        results = {
            'denoised_vs_clean': {
                'pesq': pesq_denoised_vs_clean,
                'stoi': stoi_denoised_vs_clean,
                'snr_db': snr_denoised_vs_clean
            },
            'corrupted_vs_clean': {
                'pesq': pesq_corrupted_vs_clean,
                'stoi': stoi_corrupted_vs_clean,
                'snr_db': snr_corrupted_vs_clean
            },
            'improvement': {
                'pesq': pesq_improvement,
                'stoi': stoi_improvement,
                'snr_db': snr_improvement
            },
            'sample_rate': sample_rate,
            'duration_seconds': min_length / sample_rate
        }
        
        return results
        
    except Exception as e:
        raise

def process_single_method(clean_dir: str, corrupted_dir: str, denoised_dir: str, 
                         method_name: str, max_files: int = None) -> dict:
    """
    Process files for a single denoising method.
    
    Args:
        clean_dir: Directory containing clean audio files
        corrupted_dir: Directory containing corrupted audio files
        denoised_dir: Directory containing denoised audio files
        method_name: Name of the denoising method
        max_files: Maximum number of files to process
    
    Returns:
        Dictionary containing method statistics
    """
    print(f"\n🔬 Evaluating {method_name} method...")
    print("-" * 40)
    
    # Validate directories
    if not validate_directories(clean_dir, corrupted_dir, denoised_dir):
        print(f"✗ Skipping {method_name} - directory validation failed")
        return {}
    
    # Print directory summary
    print_directory_summary(clean_dir, corrupted_dir, denoised_dir)
    
    # Find common files
    common_files = find_common_files(clean_dir, corrupted_dir, denoised_dir)
    
    if not common_files:
        print(f"✗ No common files found for {method_name}")
        return {}
    
    # Limit files if max_files is specified
    if max_files is not None:
        if max_files <= 0:
            print("✗ max_files must be a positive number.")
            return {}
        if max_files > len(common_files):
            print(f"⚠️  Requested {max_files} files, but only {len(common_files)} files available for {method_name}")
            max_files = len(common_files)
        
        common_files = common_files[:max_files]
        print(f"📋 Processing {len(common_files)} files for {method_name}")
    else:
        print(f"📋 Processing all {len(common_files)} files for {method_name}")
    
    # Process files with progress bar
    successful_evaluations = 0
    failed_evaluations = 0
    method_stats = {
        'method_name': method_name,
        'total_files': len(common_files),
        'successful_evaluations': 0,
        'failed_evaluations': 0,
        'metrics': {
            'pesq_improvements': [],
            'stoi_improvements': [],
            'snr_improvements': []
        }
    }
    
    for filename in tqdm(common_files, desc=f"Evaluating {method_name}", unit="file"):
        try:
            # Construct file paths
            clean_file = get_file_paths(clean_dir, filename)
            corrupted_file = get_file_paths(corrupted_dir, filename)
            denoised_file = get_file_paths(denoised_dir, filename)
            
            # Evaluate denoising performance
            results = evaluate_denoising_performance_silent(clean_file, corrupted_file, denoised_file)
            
            # Save results with method name
            evaluation_name = f"{method_name}_{filename}"
            save_evaluation_results(results, clean_file, corrupted_file, denoised_file, evaluation_name)
            
            # Collect statistics
            method_stats['metrics']['pesq_improvements'].append(results['improvement']['pesq'])
            method_stats['metrics']['stoi_improvements'].append(results['improvement']['stoi'])
            method_stats['metrics']['snr_improvements'].append(results['improvement']['snr_db'])
            
            successful_evaluations += 1
            
        except Exception as e:
            print(f"\n✗ Error processing {filename} for {method_name}: {e}")
            failed_evaluations += 1
    
    # Update method statistics
    method_stats['successful_evaluations'] = successful_evaluations
    method_stats['failed_evaluations'] = failed_evaluations
    
    # Calculate summary statistics
    if successful_evaluations > 0:
        method_stats['summary'] = {
            'pesq': {
                'mean': np.mean(method_stats['metrics']['pesq_improvements']),
                'std': np.std(method_stats['metrics']['pesq_improvements']),
                'min': np.min(method_stats['metrics']['pesq_improvements']),
                'max': np.max(method_stats['metrics']['pesq_improvements'])
            },
            'stoi': {
                'mean': np.mean(method_stats['metrics']['stoi_improvements']),
                'std': np.std(method_stats['metrics']['stoi_improvements']),
                'min': np.min(method_stats['metrics']['stoi_improvements']),
                'max': np.max(method_stats['metrics']['stoi_improvements'])
            },
            'snr': {
                'mean': np.mean(method_stats['metrics']['snr_improvements']),
                'std': np.std(method_stats['metrics']['snr_improvements']),
                'min': np.min(method_stats['metrics']['snr_improvements']),
                'max': np.max(method_stats['metrics']['snr_improvements'])
            }
        }
    
    print(f"✅ {method_name} evaluation complete!")
    print(f"   Successful evaluations: {successful_evaluations}")
    print(f"   Failed evaluations: {failed_evaluations}")
    
    return method_stats

def process_all_methods(max_files: int = None, save_audio: bool = True):
    """
    Process files for all denoising methods and generate comparative results.
    
    Args:
        max_files: Maximum number of files to process. If None, processes all files.
        save_audio: Whether to save best/worst audio files (default: True)
    """
    # Directory paths
    clean_dir = "test/clean"
    corrupted_dir = "test/noisy"
    
    print("🔍 Multi-Method Denoising Performance Evaluation")
    print("=" * 60)
    print("This evaluation compares all denoising methods present in outputs/")
    print("Higher scores indicate better denoising performance.\n")
    
    # Get all denoising methods
    denoising_methods = get_denoising_methods()
    
    if not denoising_methods:
        print("✗ No denoising methods found in outputs/ directory")
        return
    
    print(f"📋 Found {len(denoising_methods)} denoising methods:")
    for method in denoising_methods:
        print(f"   - {method}")
    print()
    
    # Clear previous evaluation history
    clear_evaluation_history()
    
    # Process each method
    all_method_stats = {}
    
    for method_name in denoising_methods:
        denoised_dir = f"outputs/{method_name}"
        method_stats = process_single_method(clean_dir, corrupted_dir, denoised_dir, method_name, max_files)
        
        if method_stats:
            all_method_stats[method_name] = method_stats
    
    # Print comparative summary
    print_comparative_summary(all_method_stats)
    
    # Create comparative visualizations
    if all_method_stats:
        create_comparative_charts(all_method_stats)
        
        # Save improvement scores data for each method
        evaluation_history = get_evaluation_history()
        save_improvement_scores_data(evaluation_history)
        
        # Save results to CSV
        save_evaluation_history_to_csv()
        
        # Save best/worst audio files (if enabled)
        if save_audio:
            save_best_worst_audio_files(evaluation_history)
        else:
            print("⏭️  Skipping audio file saving (--no-audio-save flag used)")
        
        print(f"\n📊 Results saved:")
        print(f"   - CSV file with all evaluation data")
        print(f"   - Comparative charts for all methods")
        print(f"   - Improvement scores data for each method")
        if save_audio:
            print(f"   - Best/worst audio files for each method")
    else:
        print("\n✗ No successful evaluations to visualize.")

def print_comparative_summary(all_method_stats: dict):
    """
    Print a comparative summary of all denoising methods.
    
    Args:
        all_method_stats: Dictionary containing statistics for all methods
    """
    if not all_method_stats:
        print("✗ No method statistics available")
        return
    
    print("\n📊 Comparative Performance Summary")
    print("=" * 60)
    
    # Create comparison table
    print(f"{'Method':<20} {'PESQ Mean':<12} {'STOI Mean':<12} {'SNR Mean':<12} {'Success Rate':<12}")
    print("-" * 80)
    
    for method_name, stats in all_method_stats.items():
        if 'summary' in stats:
            success_rate = (stats['successful_evaluations'] / stats['total_files']) * 100
            print(f"{method_name:<20} "
                  f"{stats['summary']['pesq']['mean']:<12.4f} "
                  f"{stats['summary']['stoi']['mean']:<12.4f} "
                  f"{stats['summary']['snr']['mean']:<12.4f} "
                  f"{success_rate:<12.1f}%")
    
    print("\n🏆 Best Performing Methods:")
    print("-" * 40)
    
    # Find best methods for each metric
    best_pesq = max(all_method_stats.items(), 
                    key=lambda x: x[1]['summary']['pesq']['mean'] if 'summary' in x[1] else float('-inf'))
    best_stoi = max(all_method_stats.items(), 
                    key=lambda x: x[1]['summary']['stoi']['mean'] if 'summary' in x[1] else float('-inf'))
    best_snr = max(all_method_stats.items(), 
                   key=lambda x: x[1]['summary']['snr']['mean'] if 'summary' in x[1] else float('-inf'))
    
    print(f"🥇 Best PESQ: {best_pesq[0]} ({best_pesq[1]['summary']['pesq']['mean']:.4f})")
    print(f"🥇 Best STOI: {best_stoi[0]} ({best_stoi[1]['summary']['stoi']['mean']:.4f})")
    print(f"🥇 Best SNR:  {best_snr[0]} ({best_snr[1]['summary']['snr']['mean']:.4f})")
    
    print()

if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Multi-Method Audio Denoising Evaluation Tool")
    parser.add_argument(
        "--max-files", 
        type=int, 
        default=None,
        help="Maximum number of files to process per method (default: process all files)"
    )
    parser.add_argument(
        "--sample", 
        type=int, 
        default=None,
        help="Alias for --max-files (for convenience)"
    )
    parser.add_argument(
        "--no-audio-save",
        action="store_true",
        help="Skip saving best/worst audio files"
    )
    parser.add_argument(
        "--single-method",
        type=str,
        help="Evaluate only a specific method (e.g., 'unet16k_results')"
    )
    
    args = parser.parse_args()
    
    # Use --sample if provided, otherwise use --max-files
    max_files = args.sample if args.sample is not None else args.max_files
    
    # Run the evaluation
    if args.single_method:
        # Single method evaluation
        clean_dir = "test/clean"
        corrupted_dir = "test/noisy"
        denoised_dir = f"outputs/{args.single_method}"
        
        if not os.path.exists(denoised_dir):
            print(f"✗ Method directory not found: {denoised_dir}")
            exit(1)
        
        method_stats = process_single_method(clean_dir, corrupted_dir, denoised_dir, args.single_method, max_files)
        
        if method_stats:
            # Get evaluation history for this method
            evaluation_history = get_evaluation_history()
            
            # Print best/worst summary
            print_best_worst_summary(evaluation_history)
            
            # Create visualizations
            create_individual_bar_charts(evaluation_history)
            
            # Save improvement scores data
            save_improvement_scores_data(evaluation_history)
            
            # Save results to CSV
            save_evaluation_history_to_csv()
        else:
            print("✗ No successful evaluations for the specified method")
    else:
        # Multi-method evaluation
        process_all_methods(max_files=max_files, save_audio=not args.no_audio_save)
