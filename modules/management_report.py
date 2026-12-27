import requests
import json

OLLAMA_URL = "http://localhost:11434/api/chat"

MODEL_NAME = "llama3.2"


def generate_management_report(laboratory_data):

    prompt = f"""
You are an AI Laboratory Management Reporting Assistant.

Analyze the following synthetic laboratory operational data.

LABORATORY DATA:

{json.dumps(laboratory_data, indent=2)}

Prepare a management report using these sections:

1. Executive Summary
2. Laboratory Workload Analysis
3. Sample Rejection Analysis
4. Quality Control Analysis
5. Turnaround Time Analysis
6. Branch Performance
7. Operational Challenges
8. Recommended Improvements

Rules:

- Use only the supplied data.
- Never invent statistics.
- Clearly identify missing information.
- Do not make clinical diagnoses.
- Do not authorize patient result release.
- Distinguish observations from recommendations.
- Mention when data quality limits interpretation.

This is an operational management report.
Human review is required.
"""

    try:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,
                "options": {
                    "temperature": 0.2
                }
            },
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]

    except requests.exceptions.ConnectionError:

        return "Ollama connection failed. Start Ollama first."

    except requests.exceptions.Timeout:

        return "AI response timed out. Please try again."

    except Exception as error:

        return f"Management Report Error: {str(error)}"