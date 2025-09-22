"""
Evaluation Manager Module
Handles evaluation history, saving/loading results, and data management.
"""

import csv
from datetime import datetime
from typing import Dict, List, Any

# Global evaluation history storage
evaluation_history = []

def save_evaluation_results(results: Dict[str, Any], clean_file: str, corrupted_file: str, 
                           denoised_file: str, evaluation_name: str = None) -> None:
    """
    Save evaluation results to the global history.
    
    Args:
        results: Dictionary containing evaluation metrics
        clean_file: Path to clean reference file
        corrupted_file: Path to corrupted file
        denoised_file: Path to denoised file
        evaluation_name: Optional name for this evaluation
    """
    if evaluation_name is None:
        evaluation_name = f"evaluation_{len(evaluation_history) + 1}"
    
    evaluation_record = {
        'evaluation_name': evaluation_name,
        'clean_file': clean_file,
        'corrupted_file': corrupted_file,
        'denoised_file': denoised_file,
        'results': results,
        'timestamp': datetime.now().isoformat()
    }
    
    evaluation_history.append(evaluation_record)

def save_evaluation_history_to_csv(filename: str = None) -> None:
    """
    Save evaluation history to a CSV file.
    
    Args:
        filename: Optional filename, defaults to timestamped name
    """
    if not evaluation_history:
        print("✗ No evaluation history to save")
        return
    
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"evaluation_results_{timestamp}.csv"
    
    # Define CSV fieldnames
    fieldnames = [
        'evaluation_name', 'clean_file', 'corrupted_file', 'denoised_file',
        'pesq_denoised_vs_clean', 'stoi_denoised_vs_clean', 'snr_denoised_vs_clean',
        'pesq_corrupted_vs_clean', 'stoi_corrupted_vs_clean', 'snr_corrupted_vs_clean',
        'pesq_denoised_vs_corrupted', 'stoi_denoised_vs_corrupted', 'snr_denoised_vs_corrupted',
        'pesq_improvement', 'stoi_improvement', 'snr_improvement',
        'sample_rate', 'duration_seconds', 'timestamp'
    ]
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for eval_record in evaluation_history:
                row = {
                    'evaluation_name': eval_record['evaluation_name'],
                    'clean_file': eval_record['clean_file'],
                    'corrupted_file': eval_record['corrupted_file'],
                    'denoised_file': eval_record['denoised_file'],
                    'timestamp': eval_record['timestamp']
                }
                
                # Add results data
                results = eval_record['results']
                row.update({
                    'pesq_denoised_vs_clean': results['denoised_vs_clean']['pesq'],
                    'stoi_denoised_vs_clean': results['denoised_vs_clean']['stoi'],
                    'snr_denoised_vs_clean': results['denoised_vs_clean']['snr_db'],
                    'pesq_corrupted_vs_clean': results['corrupted_vs_clean']['pesq'],
                    'stoi_corrupted_vs_clean': results['corrupted_vs_clean']['stoi'],
                    'snr_corrupted_vs_clean': results['corrupted_vs_clean']['snr_db'],
                    'pesq_denoised_vs_corrupted': results['denoised_vs_corrupted']['pesq'],
                    'stoi_denoised_vs_corrupted': results['denoised_vs_corrupted']['stoi'],
                    'snr_denoised_vs_corrupted': results['denoised_vs_corrupted']['snr_db'],
                    'pesq_improvement': results['improvement']['pesq'],
                    'stoi_improvement': results['improvement']['stoi'],
                    'snr_improvement': results['improvement']['snr_db'],
                    'sample_rate': results['sample_rate'],
                    'duration_seconds': results['duration_seconds']
                })
                
                writer.writerow(row)
        
        print(f"✓ Evaluation history saved to {filename}")
        
    except Exception as e:
        print(f"✗ Error saving evaluation history: {e}")

def get_evaluation_history() -> List[Dict[str, Any]]:
    """
    Get the current evaluation history.
    
    Returns:
        List of evaluation records
    """
    return evaluation_history

def clear_evaluation_history() -> None:
    """
    Clear the evaluation history.
    """
    global evaluation_history
    evaluation_history = []
    print("✓ Evaluation history cleared") 