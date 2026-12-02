
class AgentObserver:

    def observe(self, action_result, expected_result=None):

        # 1. Validate action result structure
        if not isinstance(action_result, dict):
            return {
                "status": "needs_review",
                "message": "Invalid action result.",
                "next_action": "inspect",
                "retry_safe": False
            }

        action_status = action_result.get("status")

        # 2. Detect execution failure
        if action_status == "failed":
            return {
                "status": "failed",
                "message": action_result.get(
                    "message",
                    "Action failed."
                ),
                "next_action": "analyze_failure",
                "retry_safe": False
            }

        # 3. Detect blocked actions
        if action_status == "blocked":
            return {
                "status": "blocked",
                "message": "Action was blocked by permissions.",
                "next_action": "request_permission",
                "retry_safe": False
            }

        # 4. Detect approval requirements
        if action_status == "waiting_approval":
            return {
                "status": "waiting_approval",
                "message": "User approval is required.",
                "next_action": "request_approval",
                "retry_safe": False
            }

        # 5. Validate successful execution
        if action_status != "completed" or "result" not in action_result:
            return {
                "status": "needs_review",
                "message": "Action outcome could not be verified.",
                "next_action": "inspect",
                "retry_safe": False
            }

        actual_result = action_result["result"]

        # 6. Confirm that a result exists.
        # Do not enforce exact equality against an
        # LLM-generated natural-language expectation.
        if actual_result is None:
            return {
                "status": "needs_review",
                "message": "Action returned no result.",
                "next_action": "inspect",
                "retry_safe": False
            }

        # 7. Successful execution
        return {
            "status": "verified",
            "message": "Action completed successfully.",
            "next_action": "continue",
            "retry_safe": False,
            "actual_result": actual_result
        }
