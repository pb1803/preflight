import os
import sys
import subprocess
import requests

def main():
    api_url = os.getenv("PREFLIGHT_API_URL")
    
    if not api_url:
        print("Error: PREFLIGHT_API_URL secret is not set.")
        sys.exit(1)

    # Get the diff of the latest commit/PR changes
    result = subprocess.run(["git", "diff", "HEAD^1", "HEAD"], capture_output=True, text=True)
    diff_text = result.stdout

    if not diff_text.strip():
        print("No diff found to analyze.")
        return

    print(f"Sending diff of length {len(diff_text)} characters to Preflight API...")
    
    try:
        response = requests.post(f"{api_url}/predict", json={"diff": diff_text}, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        prob = data.get("failure_probability", 0.0)
        risk = data.get("risk_level", "Unknown")
        
        comment_body = (
            f"### ✈️ Preflight CI Risk Assessment\n\n"
            f"| Metric | Value |\n"
            f"| :--- | :--- |\n"
            f"| **Failure Probability** | {prob * 100:.2f}% |\n"
            f"| **Risk Assessment** | **{risk}** |\n\n"
            f"*Analyzed via CodeBERT fine-tuned model.*"
        )
        
        print("Prediction received successfully!")
        with open("comment.txt", "w", encoding="utf-8") as f:
            f.write(comment_body)
            
    except Exception as e:
        print(f"Failed to get prediction from Preflight API: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
