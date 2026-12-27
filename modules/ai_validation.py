def validate_ai_response(answer, sources):

    if not answer or not answer.strip():

        return {
            "valid": False,
            "message": "AI returned an empty response."
        }

    if not sources:

        return {
            "valid": False,
            "message": "No supporting documents were retrieved."
        }

    return {
        "valid": True,
        "message": "Supporting document sources retrieved."
    }