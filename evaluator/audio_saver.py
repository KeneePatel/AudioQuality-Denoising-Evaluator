"""
Audio Saver Module
Handles saving the best and worst performing audio files based on improvement metrics.
"""

import os
import shutil
import json
import numpy as np
from datetime import datetime
from typing import List, Dict, Tuple

def find_best_worst_files(evaluation_history: List[Dict]) -> Dict[str, Dict[str, str]]:
    """
    Find the best and worst performing files for each metric within a single method.
    
    Args:
        evaluation_history: List of evaluation records
    
    Returns:
        Dictionary containing best and worst files for each metric
    """
    if not evaluation_history:
        return {}
    
    # Initialize tracking variables
    best_worst = {
        'pesq': {'best': None, 'worst': None},
        'stoi': {'best': None, 'worst': None},
        'snr': {'best': None, 'worst': None}
    }
    
    best_scores = {'pesq': float('-inf'), 'stoi': float('-inf'), 'snr': float('-inf')}
    worst_scores = {'pesq': float('inf'), 'stoi': float('inf'), 'snr': float('inf')}
    
    # Find best and worst scores
    for eval_record in evaluation_history:
        results = eval_record['results']
        evaluation_name = eval_record['evaluation_name']
        
        # Get improvement scores
        pesq_score = results['improvement']['pesq']
        stoi_score = results['improvement']['stoi']
        snr_score = results['improvement']['snr_db']
        
        # Check PESQ
        if not (pesq_score != pesq_score):  # Check if not NaN
            if pesq_score > best_scores['pesq']:
                best_scores['pesq'] = pesq_score
                best_worst['pesq']['best'] = evaluation_name
            if pesq_score < worst_scores['pesq']:
                worst_scores['pesq'] = pesq_score
                best_worst['pesq']['worst'] = evaluation_name
        
        # Check STOI
        if not (stoi_score != stoi_score):  # Check if not NaN
            if stoi_score > best_scores['stoi']:
                best_scores['stoi'] = stoi_score
                best_worst['stoi']['best'] = evaluation_name
            if stoi_score < worst_scores['stoi']:
                worst_scores['stoi'] = stoi_score
                best_worst['stoi']['worst'] = evaluation_name
        
        # Check SNR
        if not (snr_score != snr_score):  # Check if not NaN
            if snr_score > best_scores['snr']:
                best_scores['snr'] = snr_score
                best_worst['snr']['best'] = evaluation_name
            if snr_score < worst_scores['snr']:
                worst_scores['snr'] = snr_score
                best_worst['snr']['worst'] = evaluation_name
    
    return best_worst

def find_best_worst_across_all_methods(evaluation_history: List[Dict]) -> Dict[str, Dict[str, Dict]]:
    """
    Find the best and worst performing files across all methods for each metric.
    
    Args:
        evaluation_history: List of evaluation records
    
    Returns:
        Dictionary containing best and worst files for each metric across all methods
    """
    if not evaluation_history:
        return {}
    
    # Initialize tracking variables
    best_worst = {
        'pesq': {
            'best': {'evaluation_name': None, 'method': None, 'score': float('-inf')},
            'worst': {'evaluation_name': None, 'method': None, 'score': float('inf')}
        },
        'stoi': {
            'best': {'evaluation_name': None, 'method': None, 'score': float('-inf')},
            'worst': {'evaluation_name': None, 'method': None, 'score': float('inf')}
        },
        'snr': {
            'best': {'evaluation_name': None, 'method': None, 'score': float('-inf')},
            'worst': {'evaluation_name': None, 'method': None, 'score': float('inf')}
        }
    }
    
    # Find best and worst scores across all methods
    for eval_record in evaluation_history:
        results = eval_record['results']
        evaluation_name = eval_record['evaluation_name']
        method_name = evaluation_name.split('_')[0]  # Extract method name
        
        # Get improvement scores
        pesq_score = results['improvement']['pesq']
        stoi_score = results['improvement']['stoi']
        snr_score = results['improvement']['snr_db']
        
        # Check PESQ
        if not (pesq_score != pesq_score):  # Check if not NaN
            if pesq_score > best_worst['pesq']['best']['score']:
                best_worst['pesq']['best'] = {
                    'evaluation_name': evaluation_name,
                    'method': method_name,
                    'score': pesq_score
                }
            if pesq_score < best_worst['pesq']['worst']['score']:
                best_worst['pesq']['worst'] = {
                    'evaluation_name': evaluation_name,
                    'method': method_name,
                    'score': pesq_score
                }
        
        # Check STOI
        if not (stoi_score != stoi_score):  # Check if not NaN
            if stoi_score > best_worst['stoi']['best']['score']:
                best_worst['stoi']['best'] = {
                    'evaluation_name': evaluation_name,
                    'method': method_name,
                    'score': stoi_score
                }
            if stoi_score < best_worst['stoi']['worst']['score']:
                best_worst['stoi']['worst'] = {
                    'evaluation_name': evaluation_name,
                    'method': method_name,
                    'score': stoi_score
                }
        
        # Check SNR
        if not (snr_score != snr_score):  # Check if not NaN
            if snr_score > best_worst['snr']['best']['score']:
                best_worst['snr']['best'] = {
                    'evaluation_name': evaluation_name,
                    'method': method_name,
                    'score': snr_score
                }
            if snr_score < best_worst['snr']['worst']['score']:
                best_worst['snr']['worst'] = {
                    'evaluation_name': evaluation_name,
                    'method': method_name,
                    'score': snr_score
                }
    
    return best_worst

def find_best_worst_per_method(evaluation_history: List[Dict]) -> Dict[str, Dict[str, Dict]]:
    """
    Find the best and worst performing files for each method separately.
    
    Args:
        evaluation_history: List of evaluation records
    
    Returns:
        Dictionary containing best and worst files for each method
    """
    if not evaluation_history:
        return {}
    
    # Group evaluations by method
    method_evaluations = {}
    for eval_record in evaluation_history:
        evaluation_name = eval_record['evaluation_name']
        method_name = evaluation_name.split('_')[0]  # Extract method name
        
        if method_name not in method_evaluations:
            method_evaluations[method_name] = []
        
        method_evaluations[method_name].append(eval_record)
    
    # Find best and worst for each method
    method_best_worst = {}
    
    for method_name, evaluations in method_evaluations.items():
        best_worst = {
            'pesq': {
                'best': {'evaluation_name': None, 'score': float('-inf')},
                'worst': {'evaluation_name': None, 'score': float('inf')}
            },
            'stoi': {
                'best': {'evaluation_name': None, 'score': float('-inf')},
                'worst': {'evaluation_name': None, 'score': float('inf')}
            },
            'snr': {
                'best': {'evaluation_name': None, 'score': float('-inf')},
                'worst': {'evaluation_name': None, 'score': float('inf')}
            }
        }
        
        for eval_record in evaluations:
            results = eval_record['results']
            evaluation_name = eval_record['evaluation_name']
            
            # Get improvement scores
            pesq_score = results['improvement']['pesq']
            stoi_score = results['improvement']['stoi']
            snr_score = results['improvement']['snr_db']
            
            # Check PESQ
            if not (pesq_score != pesq_score):  # Check if not NaN
                if pesq_score > best_worst['pesq']['best']['score']:
                    best_worst['pesq']['best'] = {
                        'evaluation_name': evaluation_name,
                        'score': pesq_score
                    }
                if pesq_score < best_worst['pesq']['worst']['score']:
                    best_worst['pesq']['worst'] = {
                        'evaluation_name': evaluation_name,
                        'score': pesq_score
                    }
            
            # Check STOI
            if not (stoi_score != stoi_score):  # Check if not NaN
                if stoi_score > best_worst['stoi']['best']['score']:
                    best_worst['stoi']['best'] = {
                        'evaluation_name': evaluation_name,
                        'score': stoi_score
                    }
                if stoi_score < best_worst['stoi']['worst']['score']:
                    best_worst['stoi']['worst'] = {
                        'evaluation_name': evaluation_name,
                        'score': stoi_score
                    }
            
            # Check SNR
            if not (snr_score != snr_score):  # Check if not NaN
                if snr_score > best_worst['snr']['best']['score']:
                    best_worst['snr']['best'] = {
                        'evaluation_name': evaluation_name,
                        'score': snr_score
                    }
                if snr_score < best_worst['snr']['worst']['score']:
                    best_worst['snr']['worst'] = {
                        'evaluation_name': evaluation_name,
                        'score': snr_score
                    }
        
        method_best_worst[method_name] = best_worst
    
    return method_best_worst

def convert_numpy_types(obj):
    """
    Convert numpy types to native Python types for JSON serialization.
    
    Args:
        obj: Object that may contain numpy types
    
    Returns:
        Object with numpy types converted to native Python types
    """
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_numpy_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    else:
        return obj

def save_improvement_scores_data(evaluation_history: List[Dict], output_dir: str = None) -> None:
    """
    Save improvement scores data for each method in organized folders.
    
    Args:
        evaluation_history: List of evaluation records
        output_dir: Output directory for saved files (default: timestamped folder)
    """
    if not evaluation_history:
        print("✗ No evaluation history available for saving improvement scores")
        return
    
    # Create output directory
    if output_dir is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = f"improvement_scores_{timestamp}"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"📁 Saving improvement scores data to: {output_dir}")
    
    # Group evaluations by method
    method_evaluations = {}
    for eval_record in evaluation_history:
        evaluation_name = eval_record['evaluation_name']
        method_name = evaluation_name.split('_')[0]  # Extract method name
        
        if method_name not in method_evaluations:
            method_evaluations[method_name] = []
        
        method_evaluations[method_name].append(eval_record)
    
    # Process each method
    for method_name, evaluations in method_evaluations.items():
        method_dir = os.path.join(output_dir, method_name)
        if not os.path.exists(method_dir):
            os.makedirs(method_dir)
        
        # Extract improvement scores
        improvement_data = {
            'method_name': method_name,
            'total_files': len(evaluations),
            'evaluations': []
        }
        
        for eval_record in evaluations:
            results = eval_record['results']
            filename = eval_record['evaluation_name'].replace(f"{method_name}_", "")
            
            evaluation_data = {
                'filename': filename,
                'pesq_improvement': float(results['improvement']['pesq']),
                'stoi_improvement': float(results['improvement']['stoi']),
                'snr_improvement': float(results['improvement']['snr_db']),
                'timestamp': eval_record['timestamp']
            }
            improvement_data['evaluations'].append(evaluation_data)
        
        # Calculate statistics
        pesq_scores = [e['pesq_improvement'] for e in improvement_data['evaluations']]
        stoi_scores = [e['stoi_improvement'] for e in improvement_data['evaluations']]
        snr_scores = [e['snr_improvement'] for e in improvement_data['evaluations']]
        
        # Find best and worst for each metric
        best_worst = {
            'pesq': {
                'best': {'filename': '', 'score': float('-inf')},
                'worst': {'filename': '', 'score': float('inf')}
            },
            'stoi': {
                'best': {'filename': '', 'score': float('-inf')},
                'worst': {'filename': '', 'score': float('inf')}
            },
            'snr': {
                'best': {'filename': '', 'score': float('-inf')},
                'worst': {'filename': '', 'score': float('inf')}
            }
        }
        
        for eval_data in improvement_data['evaluations']:
            # PESQ
            if eval_data['pesq_improvement'] > best_worst['pesq']['best']['score']:
                best_worst['pesq']['best'] = {
                    'filename': eval_data['filename'],
                    'score': eval_data['pesq_improvement']
                }
            if eval_data['pesq_improvement'] < best_worst['pesq']['worst']['score']:
                best_worst['pesq']['worst'] = {
                    'filename': eval_data['filename'],
                    'score': eval_data['pesq_improvement']
                }
            
            # STOI
            if eval_data['stoi_improvement'] > best_worst['stoi']['best']['score']:
                best_worst['stoi']['best'] = {
                    'filename': eval_data['filename'],
                    'score': eval_data['stoi_improvement']
                }
            if eval_data['stoi_improvement'] < best_worst['stoi']['worst']['score']:
                best_worst['stoi']['worst'] = {
                    'filename': eval_data['filename'],
                    'score': eval_data['stoi_improvement']
                }
            
            # SNR
            if eval_data['snr_improvement'] > best_worst['snr']['best']['score']:
                best_worst['snr']['best'] = {
                    'filename': eval_data['filename'],
                    'score': eval_data['snr_improvement']
                }
            if eval_data['snr_improvement'] < best_worst['snr']['worst']['score']:
                best_worst['snr']['worst'] = {
                    'filename': eval_data['filename'],
                    'score': eval_data['snr_improvement']
                }
        
        # Add statistics to improvement data
        improvement_data['statistics'] = {
            'pesq': {
                'mean': float(sum(pesq_scores) / len(pesq_scores)),
                'std': float((sum((x - sum(pesq_scores) / len(pesq_scores)) ** 2 for x in pesq_scores) / len(pesq_scores)) ** 0.5),
                'min': float(min(pesq_scores)),
                'max': float(max(pesq_scores)),
                'best_worst': best_worst['pesq']
            },
            'stoi': {
                'mean': float(sum(stoi_scores) / len(stoi_scores)),
                'std': float((sum((x - sum(stoi_scores) / len(stoi_scores)) ** 2 for x in stoi_scores) / len(stoi_scores)) ** 0.5),
                'min': float(min(stoi_scores)),
                'max': float(max(stoi_scores)),
                'best_worst': best_worst['stoi']
            },
            'snr': {
                'mean': float(sum(snr_scores) / len(snr_scores)),
                'std': float((sum((x - sum(snr_scores) / len(snr_scores)) ** 2 for x in snr_scores) / len(snr_scores)) ** 0.5),
                'min': float(min(snr_scores)),
                'max': float(max(snr_scores)),
                'best_worst': best_worst['snr']
            }
        }
        
        # Convert numpy types to native Python types
        improvement_data = convert_numpy_types(improvement_data)
        
        # Save JSON file for this method
        json_file = os.path.join(method_dir, f"{method_name}_improvement_scores.json")
        with open(json_file, 'w') as f:
            json.dump(improvement_data, f, indent=2)
        
        # Save summary text file
        summary_file = os.path.join(method_dir, f"{method_name}_summary.txt")
        with open(summary_file, 'w') as f:
            f.write(f"Improvement Scores Summary for {method_name}\n")
            f.write("=" * 50 + "\n\n")
            
            f.write(f"Total files evaluated: {improvement_data['total_files']}\n\n")
            
            for metric in ['pesq', 'stoi', 'snr']:
                f.write(f"{metric.upper()} Improvement:\n")
                f.write(f"  Mean: {improvement_data['statistics'][metric]['mean']:.6f}\n")
                f.write(f"  Std:  {improvement_data['statistics'][metric]['std']:.6f}\n")
                f.write(f"  Min:  {improvement_data['statistics'][metric]['min']:.6f}\n")
                f.write(f"  Max:  {improvement_data['statistics'][metric]['max']:.6f}\n")
                f.write(f"  Best: {improvement_data['statistics'][metric]['best_worst']['best']['filename']} ({improvement_data['statistics'][metric]['best_worst']['best']['score']:.6f})\n")
                f.write(f"  Worst: {improvement_data['statistics'][metric]['best_worst']['worst']['filename']} ({improvement_data['statistics'][metric]['best_worst']['worst']['score']:.6f})\n\n")
        
        print(f"  ✓ {method_name}: {improvement_data['total_files']} files processed")
    
    print(f"✅ Improvement scores data saved to {output_dir}")

def save_best_worst_audio_files(evaluation_history: List[Dict], output_dir: str = None) -> None:
    """
    Save the best and worst performing audio files for each metric across all methods
    AND individual method best/worst audio files.
    
    Args:
        evaluation_history: List of evaluation records
        output_dir: Output directory for saved files (default: timestamped folder)
    """
    if not evaluation_history:
        print("✗ No evaluation history available for saving audio files")
        return
    
    # Create output directory
    if output_dir is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = f"best_worst_audio_{timestamp}"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"📁 Saving best/worst audio files to: {output_dir}")
    
    # 1. Save cross-method best/worst files
    cross_method_dir = os.path.join(output_dir, "cross_method")
    if not os.path.exists(cross_method_dir):
        os.makedirs(cross_method_dir)
    
    # Find best and worst files across all methods
    cross_method_best_worst = find_best_worst_across_all_methods(evaluation_history)
    
    # Create subdirectories for each metric
    for metric in ['pesq', 'stoi', 'snr']:
        metric_dir = os.path.join(cross_method_dir, metric.upper())
        if not os.path.exists(metric_dir):
            os.makedirs(metric_dir)
        
        # Save best file
        if cross_method_best_worst[metric]['best']['evaluation_name']:
            save_audio_file_set(
                evaluation_history, 
                cross_method_best_worst[metric]['best']['evaluation_name'], 
                os.path.join(metric_dir, 'best'),
                f"Best {metric.upper()} Improvement ({cross_method_best_worst[metric]['best']['method']})"
            )
        
        # Save worst file
        if cross_method_best_worst[metric]['worst']['evaluation_name']:
            save_audio_file_set(
                evaluation_history, 
                cross_method_best_worst[metric]['worst']['evaluation_name'], 
                os.path.join(metric_dir, 'worst'),
                f"Worst {metric.upper()} Improvement ({cross_method_best_worst[metric]['worst']['method']})"
            )
    
    # Create cross-method summary file
    cross_summary_file = os.path.join(cross_method_dir, "cross_method_summary.txt")
    with open(cross_summary_file, 'w') as f:
        f.write("Best and Worst Audio Files Across All Methods\n")
        f.write("=" * 50 + "\n\n")
        
        for metric in ['pesq', 'stoi', 'snr']:
            f.write(f"{metric.upper()} Improvement:\n")
            f.write("-" * 30 + "\n")
            
            if cross_method_best_worst[metric]['best']['evaluation_name']:
                f.write(f"  🥇 Best: {cross_method_best_worst[metric]['best']['evaluation_name']}\n")
                f.write(f"      Method: {cross_method_best_worst[metric]['best']['method']}\n")
                f.write(f"      Score: {cross_method_best_worst[metric]['best']['score']:.6f}\n")
            
            if cross_method_best_worst[metric]['worst']['evaluation_name']:
                f.write(f"  🥉 Worst: {cross_method_best_worst[metric]['worst']['evaluation_name']}\n")
                f.write(f"      Method: {cross_method_best_worst[metric]['worst']['method']}\n")
                f.write(f"      Score: {cross_method_best_worst[metric]['worst']['score']:.6f}\n")
            
            f.write("\n")
    
    # 2. Save individual method best/worst files
    individual_methods_dir = os.path.join(output_dir, "individual_methods")
    if not os.path.exists(individual_methods_dir):
        os.makedirs(individual_methods_dir)
    
    # Find best and worst files for each method
    method_best_worst = find_best_worst_per_method(evaluation_history)
    
    for method_name, best_worst in method_best_worst.items():
        method_dir = os.path.join(individual_methods_dir, method_name)
        if not os.path.exists(method_dir):
            os.makedirs(method_dir)
        
        # Create subdirectories for each metric
        for metric in ['pesq', 'stoi', 'snr']:
            metric_dir = os.path.join(method_dir, metric.upper())
            if not os.path.exists(metric_dir):
                os.makedirs(metric_dir)
            
            # Save best file for this method
            if best_worst[metric]['best']['evaluation_name']:
                save_audio_file_set(
                    evaluation_history, 
                    best_worst[metric]['best']['evaluation_name'], 
                    os.path.join(metric_dir, 'best'),
                    f"Best {metric.upper()} Improvement ({method_name})"
                )
            
            # Save worst file for this method
            if best_worst[metric]['worst']['evaluation_name']:
                save_audio_file_set(
                    evaluation_history, 
                    best_worst[metric]['worst']['evaluation_name'], 
                    os.path.join(metric_dir, 'worst'),
                    f"Worst {metric.upper()} Improvement ({method_name})"
                )
        
        # Create method summary file
        method_summary_file = os.path.join(method_dir, f"{method_name}_summary.txt")
        with open(method_summary_file, 'w') as f:
            f.write(f"Best and Worst Audio Files for {method_name}\n")
            f.write("=" * 50 + "\n\n")
            
            for metric in ['pesq', 'stoi', 'snr']:
                f.write(f"{metric.upper()} Improvement:\n")
                f.write("-" * 30 + "\n")
                
                if best_worst[metric]['best']['evaluation_name']:
                    f.write(f"  🥇 Best: {best_worst[metric]['best']['evaluation_name']}\n")
                    f.write(f"      Score: {best_worst[metric]['best']['score']:.6f}\n")
                
                if best_worst[metric]['worst']['evaluation_name']:
                    f.write(f"  🥉 Worst: {best_worst[metric]['worst']['evaluation_name']}\n")
                    f.write(f"      Score: {best_worst[metric]['worst']['score']:.6f}\n")
                
                f.write("\n")
    
    # Create overall summary file
    overall_summary_file = os.path.join(output_dir, "overall_summary.txt")
    with open(overall_summary_file, 'w') as f:
        f.write("Best and Worst Audio Files Summary\n")
        f.write("=" * 50 + "\n\n")
        
        f.write("This folder contains:\n")
        f.write("1. cross_method/ - Best and worst performers across all methods\n")
        f.write("2. individual_methods/ - Best and worst performers within each method\n\n")
        
        f.write("Cross-Method Results:\n")
        f.write("-" * 25 + "\n")
        for metric in ['pesq', 'stoi', 'snr']:
            if cross_method_best_worst[metric]['best']['evaluation_name']:
                f.write(f"{metric.upper()} - Best: {cross_method_best_worst[metric]['best']['evaluation_name']} ({cross_method_best_worst[metric]['best']['method']})\n")
            if cross_method_best_worst[metric]['worst']['evaluation_name']:
                f.write(f"{metric.upper()} - Worst: {cross_method_best_worst[metric]['worst']['evaluation_name']} ({cross_method_best_worst[metric]['worst']['method']})\n")
        
        f.write("\nIndividual Method Results:\n")
        f.write("-" * 28 + "\n")
        for method_name in method_best_worst.keys():
            f.write(f"{method_name}/ - Contains best/worst for this method\n")
    
    print(f"✅ Best/worst audio files saved to {output_dir}")
    print(f"   - Cross-method results: {cross_method_dir}")
    print(f"   - Individual method results: {individual_methods_dir}")

def save_audio_file_set(evaluation_history: List[Dict], evaluation_name: str, 
                       output_dir: str, description: str) -> None:
    """
    Save a set of audio files (clean, corrupted, denoised) for a specific evaluation.
    
    Args:
        evaluation_history: List of evaluation records
        evaluation_name: Name of the evaluation to save
        output_dir: Directory to save the files
        description: Description for logging
    """
    # Find the evaluation record
    eval_record = None
    for record in evaluation_history:
        if record['evaluation_name'] == evaluation_name:
            eval_record = record
            break
    
    if not eval_record:
        print(f"✗ Could not find evaluation: {evaluation_name}")
        return
    
    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Get file paths
    clean_file = eval_record['clean_file']
    corrupted_file = eval_record['corrupted_file']
    denoised_file = eval_record['denoised_file']
    
    # Get improvement scores for the filename
    results = eval_record['results']
    pesq_improvement = results['improvement']['pesq']
    stoi_improvement = results['improvement']['stoi']
    snr_improvement = results['improvement']['snr_db']
    
    # Create descriptive filename
    base_filename = f"{evaluation_name}_pesq{pesq_improvement:.3f}_stoi{stoi_improvement:.3f}_snr{snr_improvement:.3f}"
    
    try:
        # Copy files with descriptive names
        shutil.copy2(clean_file, os.path.join(output_dir, f"{base_filename}_clean.wav"))
        shutil.copy2(corrupted_file, os.path.join(output_dir, f"{base_filename}_corrupted.wav"))
        shutil.copy2(denoised_file, os.path.join(output_dir, f"{base_filename}_denoised.wav"))
        
        # Create info file
        info_file = os.path.join(output_dir, f"{base_filename}_info.txt")
        with open(info_file, 'w') as f:
            f.write(f"Audio File Set: {description}\n")
            f.write(f"Original Evaluation: {evaluation_name}\n")
            f.write(f"Timestamp: {eval_record['timestamp']}\n\n")
            f.write("Improvement Scores:\n")
            f.write(f"  PESQ Improvement: {pesq_improvement:.6f}\n")
            f.write(f"  STOI Improvement: {stoi_improvement:.6f}\n")
            f.write(f"  SNR Improvement: {snr_improvement:.6f} dB\n\n")
            f.write("File Descriptions:\n")
            f.write(f"  {base_filename}_clean.wav - Clean reference audio\n")
            f.write(f"  {base_filename}_corrupted.wav - Corrupted/noisy audio\n")
            f.write(f"  {base_filename}_denoised.wav - Denoised audio\n")
        
        print(f"  ✓ {description}: {evaluation_name}")
        
    except Exception as e:
        print(f"  ✗ Error saving {description} files: {e}")

def print_best_worst_summary(evaluation_history: List[Dict]) -> None:
    """
    Print a summary of the best and worst performing files across all methods.
    
    Args:
        evaluation_history: List of evaluation records
    """
    if not evaluation_history:
        return
    
    best_worst = find_best_worst_across_all_methods(evaluation_history)
    
    print("\n🏆 Best and Worst Performance Summary (Across All Methods):")
    print("=" * 60)
    
    for metric in ['pesq', 'stoi', 'snr']:
        metric_upper = metric.upper()
        print(f"\n{metric_upper} Improvement:")
        
        if best_worst[metric]['best']['evaluation_name']:
            print(f"  🥇 Best: {best_worst[metric]['best']['evaluation_name']} "
                  f"({best_worst[metric]['best']['method']}) - Score: {best_worst[metric]['best']['score']:.6f}")
        
        if best_worst[metric]['worst']['evaluation_name']:
            print(f"  🥉 Worst: {best_worst[metric]['worst']['evaluation_name']} "
                  f"({best_worst[metric]['worst']['method']}) - Score: {best_worst[metric]['worst']['score']:.6f}")
    
    print() 