
from cortex.agent.conversation_engine import ConversationEngine
from cortex.agent.pipeline import CortexPipeline
from cortex.agent.default_tools import create_default_tools
from cortex.agent.intent_router import classify_request
from cortex.memory.session import SessionManager
from cortex.voice.voice_conversation import VoiceConversation


def show_menu():

    print("\n================================")
    print("       CORTEX AI AGENT")
    print("================================")

    print("\n1. Resume last conversation")
    print("2. Start new conversation")
    print("3. View previous conversations")
    print("4. Rename a conversation")
    print("5. Delete a conversation")
    print("6. Exit")

    return input("\nChoose an option: ").strip()


def display_conversations(session_manager):

    sessions = session_manager.get_all_sessions()

    if not sessions:
        print("\nNo saved conversations found.")
        return []

    print("\nSAVED CONVERSATIONS:\n")

    for index, session in enumerate(sessions, start=1):
        print(f"{index}. {session['title']}")
        print(f"   ID: {session['conversation_id']}")
        print(f"   Last message: {session.get('last_message')}")
        print()

    return sessions


def choose_conversation(session_manager):

    sessions = display_conversations(session_manager)

    if not sessions:
        return None

    choice = input(
        "Select conversation number (0 to cancel): "
    ).strip()

    if not choice.isdigit():
        print("Invalid selection.")
        return None

    selected_index = int(choice)

    if selected_index == 0:
        return None

    if selected_index < 1 or selected_index > len(sessions):
        print("Invalid conversation number.")
        return None

    return sessions[selected_index - 1]


def select_conversation(session_manager):

    selected = choose_conversation(session_manager)

    if selected is None:
        return None

    session_manager.select_session(
        selected["conversation_id"]
    )

    return selected["conversation_id"]


def save_agent_conversation(conversation, user_message, result):

    conversation.memory.save_user_message(user_message)

    if result.get("status") == "completed":

        execution_result = result.get("execution_result", {})
        result_lines = []

        for step in execution_result.get("steps", []):
            result_lines.append(
                f"{step.get('description')}: {step.get('result')}"
            )

        assistant_message = (
            "Task completed successfully.\n"
            + "\n".join(result_lines)
        )

    elif result.get("status") == "waiting_approval":

        assistant_message = (
            "The task requires user approval. "
            "Execution was paused."
        )

    elif result.get("status") == "rejected":

        assistant_message = "The pending action was rejected."

    else:

        assistant_message = (
            "The task could not be completed. "
            + str(result.get("message", "Unknown error."))
        )

    conversation.memory.save_assistant_message(
        assistant_message
    )

    return assistant_message


def get_pending_approval_step(execution_result):

    for step in execution_result.get("steps", []):

        if step.get("status") == "waiting_approval":
            return step

    return None


def handle_approval(cortex_pipeline, result):

    while result.get("status") == "waiting_approval":

        execution_result = result.get("execution_result", {})

        pending_step = get_pending_approval_step(
            execution_result
        )

        if pending_step is None:
            print("\nCORTEX Error: No pending approval step was found.")
            return {
                "status": "failed",
                "message": "Pending approval step could not be identified."
            }

        print("\n================================")
        print("       APPROVAL REQUIRED")
        print("================================")

        print("Task:", pending_step.get("description"))
        print("Tool:", pending_step.get("tool"))
        print("Arguments:", pending_step.get("arguments"))

        decision = input(
            "\nApprove this action? (yes/no): "
        ).strip().lower()

        while decision not in {"yes", "y", "no", "n"}:

            print("Please enter yes or no.")

            decision = input(
                "Approve this action? (yes/no): "
            ).strip().lower()

        approved = decision in {"yes", "y"}

        print("\nCORTEX: Processing approval decision...")

        result = cortex_pipeline.resume_execution(
            execution_id=result["execution_id"],
            step_id=pending_step["step_id"],
            approved=approved
        )

        if result.get("status") == "waiting_approval":
            print("\nCORTEX: Another action requires approval.")

        elif result.get("status") == "completed":
            print("\nCORTEX: Approved execution completed!")

        elif result.get("status") == "rejected":
            print("\nCORTEX: Action rejected. Execution stopped.")

        else:
            print("\nCORTEX: Resumed execution did not complete.")
            print(result.get("message", ""))

    return result


def handle_voice_approval(cortex_pipeline, result, voice):

    while result.get("status") == "waiting_approval":

        execution_result = result.get("execution_result", {})

        pending_step = get_pending_approval_step(
            execution_result
        )

        if pending_step is None:
            return {
                "status": "failed",
                "message": "Pending approval step could not be identified."
            }

        description = pending_step.get(
            "description",
            "Unknown action"
        )

        tool = pending_step.get("tool", "Unknown tool")
        arguments = pending_step.get("arguments", {})

        print("\n================================")
        print("       VOICE APPROVAL REQUIRED")
        print("================================")

        print("Task:", description)
        print("Tool:", tool)
        print("Arguments:", arguments)

        voice.voice_output.speak(
            f"Approval required. The action is {description}. "
            "Say yes to approve or no to reject."
        )

        while True:

            audio_file = voice.voice_input.record()

            decision = voice.speech_to_text.transcribe(
                audio_file
            ).strip().lower()

            decision = decision.replace(".", "").replace(",", "")
            decision = decision.replace("!", "").replace("?", "")

            if decision in {
                "yes", "y", "approve", "approved",
                "confirm", "yes approve"
            }:
                approved = True
                break

            if decision in {
                "no", "n", "reject", "rejected",
                "deny", "cancel", "no reject"
            }:
                approved = False
                break

            if decision in VoiceConversation.EXIT_COMMANDS:

                voice.stop()
                approved = False
                break

            voice.voice_output.speak(
                "I didn't understand. Please say yes or no."
            )

        print("\nCORTEX: Processing voice approval...")

        result = cortex_pipeline.resume_execution(
            execution_id=result["execution_id"],
            step_id=pending_step["step_id"],
            approved=approved
        )

        if result.get("status") == "waiting_approval":

            voice.voice_output.speak(
                "Another action requires your approval."
            )

        elif result.get("status") == "completed":

            print("\nCORTEX: Approved execution completed!")

        elif result.get("status") == "rejected":

            print("\nCORTEX: Action rejected.")

    return result


def display_execution_result(result):

    status = result.get("status")

    if status == "completed":

        print("\n================================")
        print("       TASK COMPLETED")
        print("================================")

        execution_result = result.get("execution_result", {})

        for step in execution_result.get("steps", []):

            print(
                f"\n{step.get('description')}: "
                f"{step.get('result')}"
            )

    elif status == "rejected":

        print("\nCORTEX: The requested action was rejected.")

    else:

        print("\nCORTEX: Task could not be completed.")
        print(result.get("message", "Unknown error."))


def start_voice_chat(conversation_id, cortex_pipeline, registry):

    conversation = ConversationEngine(conversation_id)

    available_tools = registry.get_available_tools()

    voice = VoiceConversation()

    def process_message(user_message):

        print("\nCORTEX: Understanding your request...")

        history = conversation.memory.get_history(limit=10)

        request_info = classify_request(
            user_message,
            available_tools,
            history=history
        )

        intent = request_info["intent"]

        print(f"CORTEX Intent: {intent.upper()}")

        if intent == "agent":

            result = cortex_pipeline.run(
                user_message,
                task_analysis=request_info["analysis"],
                history=history
            )

            if result.get("status") == "waiting_approval":

                result = handle_voice_approval(
                    cortex_pipeline,
                    result,
                    voice
                )

            assistant_message = save_agent_conversation(
                conversation,
                user_message,
                result
            )

            display_execution_result(result)

            return assistant_message

        response = conversation.chat(user_message)

        return response

    try:

        voice.start(process_message)

    except KeyboardInterrupt:

        voice.stop()
        print("\nCORTEX: Voice conversation stopped.")


def start_chat(conversation_id, cortex_pipeline, registry):

    print("\nChoose interaction mode:")
    print("1. Text")
    print("2. Voice")

    mode = input("\nChoose mode: ").strip()

    if mode == "2":

        start_voice_chat(
            conversation_id,
            cortex_pipeline,
            registry
        )

        return

    elif mode != "1":

        print("\nInvalid interaction mode.")
        return

    conversation = ConversationEngine(conversation_id)

    available_tools = registry.get_available_tools()

    print("\nCORTEX is ready!")
    print("Context-aware intent detection is enabled.")
    print("Type 'exit' to return to the startup menu.\n")

    while True:

        user_message = input("You: ").strip()

        if user_message.lower() == "exit":
            print("\nCORTEX: Returning to startup menu...")
            break

        if not user_message:
            continue

        try:

            print("\nCORTEX: Understanding your request...")

            history = conversation.memory.get_history(limit=10)

            request_info = classify_request(
                user_message,
                available_tools,
                history=history
            )

            intent = request_info["intent"]

            print(f"CORTEX Intent: {intent.upper()}")

            if intent == "agent":

                result = cortex_pipeline.run(
                    user_message,
                    task_analysis=request_info["analysis"],
                    history=history
                )

                if result.get("status") == "waiting_approval":

                    print("\nCORTEX: Approval is required.")

                    result = handle_approval(
                        cortex_pipeline,
                        result
                    )

                save_agent_conversation(
                    conversation,
                    user_message,
                    result
                )

                display_execution_result(result)

            else:

                response = conversation.chat(user_message)
                print(f"\nCORTEX: {response}\n")

        except Exception as error:

            print(f"\nCORTEX Error: {error}\n")


def rename_conversation(session_manager):

    selected = choose_conversation(session_manager)

    if selected is None:
        return

    new_title = input(
        "\nEnter the new conversation title: "
    ).strip()

    if not new_title:
        print("\nTitle cannot be empty.")
        return

    try:

        updated = session_manager.rename_session(
            selected["conversation_id"],
            new_title
        )

        print("\nConversation renamed successfully!")
        print("New title:", updated["title"])

    except Exception as error:

        print("\nRename failed:", error)


def delete_conversation(session_manager):

    selected = choose_conversation(session_manager)

    if selected is None:
        return

    conversation_id = selected["conversation_id"]

    print("\nYou selected:", selected["title"])

    confirmation = input(
        "Type DELETE to permanently delete this conversation: "
    ).strip()

    if confirmation != "DELETE":
        print("\nDeletion cancelled.")
        return

    try:

        session_manager.delete_session(conversation_id)
        print("\nConversation deleted successfully!")

    except Exception as error:

        print("\nDeletion failed:", error)


def main():

    print("\nCORTEX is starting...")
    print("Connecting to AI brain...")

    session_manager = SessionManager()

    registry, permission_manager = create_default_tools()

    cortex_pipeline = CortexPipeline(
        registry,
        recovery_safe_tools={"calculator", "multiply"},
        max_replans=1
    )

    cortex_pipeline.permission_manager = permission_manager
    cortex_pipeline.plan_executor.permission_manager = permission_manager

    print("\nCORTEX AI brain connected!")
    print("Registered tools:", list(registry.list_tools().keys()))
    print("Context-aware intent detection: ENABLED")
    print("Approval and resume: ENABLED")
    print("Continuous voice conversation: ENABLED")

    while True:

        choice = show_menu()

        if choice == "1":

            session = session_manager.resume_last_session()

            if session is None:
                print("\nNo previous conversation available.")
                continue

            conversation_id = session["conversation_id"]

            print(f"\nResuming: {session['title']}")

            start_chat(
                conversation_id,
                cortex_pipeline,
                registry
            )

        elif choice == "2":

            title = input(
                "\nEnter conversation title (or press Enter for default): "
            ).strip()

            if not title:
                title = "New conversation"

            conversation_id = session_manager.create_session(title)

            print(f"\nNew conversation created: {title}")

            start_chat(
                conversation_id,
                cortex_pipeline,
                registry
            )

        elif choice == "3":

            conversation_id = select_conversation(session_manager)

            if conversation_id:

                print("\nOpening selected conversation...")

                start_chat(
                    conversation_id,
                    cortex_pipeline,
                    registry
                )

        elif choice == "4":

            rename_conversation(session_manager)

        elif choice == "5":

            delete_conversation(session_manager)

        elif choice == "6":

            print("\nCORTEX: Shutting down. Goodbye!")
            break

        else:

            print("\nInvalid option. Please try again.")


if __name__ == "__main__":
    main()
