"""
Scorecard Export Module
Exports interview reports to JSON files with timestamp
"""

import json
import os
from datetime import datetime
from pathlib import Path


def export_scorecard(report: dict, output_dir: str = "outputs") -> str:
    """
    Export interview report to JSON file.
    
    Creates outputs directory if it doesn't exist.
    Filename format: scorecard_<timestamp>.json
    
    Args:
        report: Report dictionary from generate_final_report()
        output_dir: Output directory path
        
    Returns:
        Path to created file
    """
    # Create directory if needed
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"scorecard_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)
    
    # Write report to file
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, default=str)
    
    return filepath


def export_multiple_scorecards(reports: list, output_dir: str = "outputs") -> list:
    """
    Export multiple interview reports.
    
    Args:
        reports: List of report dictionaries
        output_dir: Output directory path
        
    Returns:
        List of created file paths
    """
    filepaths = []
    for report in reports:
        filepath = export_scorecard(report, output_dir)
        filepaths.append(filepath)
    
    return filepaths


def export_batch_report(reports: list, output_dir: str = "outputs") -> str:
    """
    Export multiple reports as a single batch JSON.
    
    Args:
        reports: List of report dictionaries
        output_dir: Output directory path
        
    Returns:
        Path to created batch file
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"batch_report_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)
    
    batch_data = {
        "batch_timestamp": datetime.now().isoformat(),
        "total_candidates": len(reports),
        "reports": reports
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(batch_data, f, indent=2, default=str)
    
    return filepath


def get_output_files(output_dir: str = "outputs") -> list:
    """
    List all scorecard files in output directory.
    
    Args:
        output_dir: Output directory path
        
    Returns:
        List of scorecard file paths
    """
    if not os.path.exists(output_dir):
        return []
    
    files = []
    for filename in os.listdir(output_dir):
        if filename.startswith("scorecard_") and filename.endswith(".json"):
            filepath = os.path.join(output_dir, filename)
            files.append(filepath)
    
    return sorted(files, reverse=True)  # Most recent first


def export_summary_csv(reports: list, output_file: str = "outputs/summary.csv") -> str:
    """
    Export candidate summary as CSV for easy analysis.
    
    Args:
        reports: List of report dictionaries
        output_file: Output CSV file path
        
    Returns:
        Path to created CSV file
    """
    Path(os.path.dirname(output_file)).mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        # Write header
        f.write("Candidate,Role,Decision,Clarity,Technical Accuracy,Completeness,Depth,Evidence,Confidence,Overall,AI Risk\n")
        
        # Write rows
        for report in reports:
            candidate = report.get("candidate", {})
            name = candidate.get("name", "Unknown")
            role = candidate.get("role", "Unknown")
            
            decision_data = report.get("decision", {})
            decision = decision_data.get("decision", "Unknown")
            
            scores = decision_data.get("score_summary", {})
            clarity = scores.get("clarity_avg", 0)
            accuracy = scores.get("technical_accuracy_avg", 0)
            completeness = scores.get("completeness_avg", 0)
            depth = scores.get("depth_avg", 0)
            evidence = scores.get("evidence_avg", 0)
            confidence = scores.get("confidence_avg", 0)
            overall = scores.get("overall_avg", 0)
            
            ai_risk = report.get("summary_metrics", {}).get("ai_risk_assessment", {})
            ai_score = ai_risk.get("overall_risk_score", 0)
            
            f.write(f"{name},{role},{decision},{clarity:.2f},{accuracy:.2f},{completeness:.2f},{depth:.2f},{evidence:.2f},{confidence:.2f},{overall:.2f},{ai_score:.1f}\n")
    
    return output_file
