# pre-load
from flask import request, jsonify
from flask_cors import cross_origin
from docassemble.base.util import get_config

try:
    from docassemble.webapp.app_object import app, csrf  # type: ignore
except ImportError:  # docassemble 1.10.x
    from docassemble.webapp.app_object import flaskapp as app  # type: ignore
    from docassemble.webapp.extensions import csrf  # type: ignore
try:
    from docassemble.webapp.server import api_verify, jsonify_with_status  # type: ignore
except ImportError:  # docassemble 1.10.x
    from docassemble.webapp.api.helpers import api_verify  # type: ignore
    from docassemble.webapp.utils.helpers import jsonify_with_status  # type: ignore


@app.route("/lsinterviews", methods=["GET"])
@csrf.exempt
@cross_origin(origins="*", methods=["GET", "HEAD"], automatic_options=True)
def ls_interviews():
    """
    Endpoint to retrieve interview configurations for LegalServer.

    Returns:
        JSON response:
        - On success:
            {
                "interviews": [
                    {
                        "external": bool,
                        "sites": list,
                        "interview": str, # the path of the interview
                        "name": str,
                    }
                ]
            }
        - On error:
            {
                "error": str,
                "details": str (optional)
            }
    """
    try:
        if not api_verify(roles=["legalserver"]):
            return jsonify_with_status({"error": "Role verification failed."}, 403)
        legalserver_config = get_config("legalserver")
        if not legalserver_config:
            return jsonify_with_status(
                {"error": "Legalserver configuration not found."}, 404
            )
        interview_data = legalserver_config.get("interviews", [])

        if not isinstance(interview_data, list):
            return jsonify_with_status(
                {"error": "Invalid interview list data format."}, 400
            )

        valid_interviews = []
        for item in interview_data:
            if not isinstance(item, dict) or not item.get("interview"):
                continue
            item.setdefault("external", False)
            item.setdefault("sites", [])
            item.setdefault("name", "No Name")
            valid_interviews.append(item)

        return jsonify({"interviews": valid_interviews})
    except Exception as error:
        return jsonify_with_status(
            {"error": "An internal error occurred.", "details": str(error)}, 500
        )
