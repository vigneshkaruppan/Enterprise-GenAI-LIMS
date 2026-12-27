import requests
import json
import logging
OLLAMA_URL = "http://localhost:11434/api/chat"

MODEL_NAME = "llama3.2"


def generate_ai_summary(laboratory_data):

    prompt = f"""
You are an AI Laboratory Operations Assistant.

You help diagnostic laboratory managers
understand laboratory operational performance.

Analyze the following laboratory data:

{json.dumps(laboratory_data, indent=2)}

Your responsibilities:

1. Summarize laboratory performance.
2. Identify operational concerns.
3. Analyze sample rejection patterns.
4. Explain QC performance.
5. Identify TAT monitoring priorities.
6. Suggest operational improvements.

Important rules:

- Use only the supplied data.
- Never invent statistics.
- Do not make clinical diagnoses.
- Do not authorize patient result release.
- Clearly identify missing information.
- Provide practical recommendations.

Generate the response using these headings:

1. Laboratory Performance Summary
2. Operational Concerns
3. Quality Control Observations
4. TAT Observations
5. Recommended Actions

This is an operational support report.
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

            timeout=600
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]

    except requests.exceptions.ConnectionError:

        return (
            "Ollama connection failed. "
            "Please start the Ollama service."
        )

    except requests.exceptions.Timeout:

        return (
            "AI response timed out. "
            "Please try again."
        )

    except Exception as error:

        return f"AI Error: {str(error)}"




def generate_ai_response(prompt):

    try:

        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "llama3.2",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]

    except requests.RequestException:

        logging.exception("Ollama connection failed")

        return (
            "AI service is currently unavailable. "
            "Please try again later."
        )

    except (KeyError, ValueError):

        logging.exception("Invalid AI response")

        return "Unable to process the AI response."