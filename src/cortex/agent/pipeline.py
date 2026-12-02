
import uuid

from cortex.agent.task_understanding import understand_task
from cortex.planner.planner import create_plan, create_replan
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.plan_executor import PlanExecutor
from cortex.agent.task_manager import TaskManager, TaskStatus
from cortex.agent.execution_store import ExecutionStore
from cortex.security.permission_manager import PermissionManager


class CortexPipeline:

    def __init__(
        self,
        registry: ToolRegistry,
        recovery_safe_tools=None,
        max_replans=1,
        execution_store=None
    ):
        self.registry = registry
        self.task_manager = TaskManager()
        self.permission_manager = PermissionManager()

        self.execution_store = (
            execution_store
            if execution_store is not None
            else ExecutionStore()
        )

        self.plan_executor = PlanExecutor(
            self.registry,
            self.permission_manager,
            execution_store=self.execution_store
        )

        self.recovery_safe_tools = set(recovery_safe_tools or [])

        if (
            not isinstance(max_replans, int)
            or isinstance(max_replans, bool)
            or max_replans < 0
        ):
            raise ValueError(
                "max_replans must be a non-negative integer."
            )

        self.max_replans = max_replans
        self.pending_executions = {}

    def _update_task_status(self, task_id, status):
        return self.task_manager.update_status(task_id, status)

    def _has_approval_requirement(self, execution_result):
        return any(
            step.get("status") == "waiting_approval"
            for step in execution_result.get("steps", [])
        )

    def _has_blocked_step(self, execution_result):
        return any(
            step.get("status") == "blocked"
            for step in execution_result.get("steps", [])
        )

    def _get_failed_tool(self, execution_result):
        for step in execution_result.get("steps", []):
            if step.get("status") == "failed":
                return step.get("tool")

        return None

    def _can_attempt_recovery(self, execution_result):
        failed_tool = self._get_failed_tool(execution_result)

        if failed_tool is None:
            return False

        if failed_tool not in self.recovery_safe_tools:
            return False

        if self._has_approval_requirement(execution_result):
            return False

        if self._has_blocked_step(execution_result):
            return False

        return True

    def run(
        self,
        user_request,
        task_analysis=None,
        history=None
    ):

        task = self.task_manager.create_task(user_request)
        task_id = task["task_id"]

        execution_history = []
        execution_id = str(uuid.uuid4())

        try:
            self._update_task_status(
                task_id,
                TaskStatus.RUNNING
            )

            print(f"\nCORTEX TASK ID: {task_id}")
            print(f"CORTEX EXECUTION ID: {execution_id}")

            if task_analysis is None:
                print("\nCORTEX: Understanding your request...")

                analysis = understand_task(
                    user_request,
                    history=history
                )
            else:
                print("\nCORTEX: Reusing existing task analysis...")
                analysis = task_analysis

            if not isinstance(analysis, str) or not analysis.strip():
                raise ValueError("Task analysis is invalid.")

            print("\n========== TASK ANALYSIS ==========")
            print(analysis)

            print("\nCORTEX: Creating execution plan...")

            available_tools = self.registry.get_available_tools()

            current_plan = create_plan(
                analysis,
                available_tools
            )

            print("\n========== CORTEX PLAN ==========")
            print(current_plan)

            if current_plan.get("missing_information"):
                self._update_task_status(
                    task_id,
                    TaskStatus.FAILED
                )

                return {
                    "task": self.task_manager.get_task(task_id),
                    "status": "failed",
                    "message": "Required information is missing.",
                    "missing_information": current_plan[
                        "missing_information"
                    ]
                }

            execution_result = None
            recovery_count = 0

            while True:
                print("\nCORTEX: Executing plan...")

                execution_result = self.plan_executor.execute_plan(
                    current_plan,
                    execution_id=execution_id
                )

                execution_history.append({
                    "attempt": recovery_count + 1,
                    "plan": current_plan,
                    "execution_result": execution_result
                })

                print("\n========== EXECUTION RESULT ==========")
                print(execution_result)

                if execution_result["status"] == "completed":
                    break

                if self._has_approval_requirement(execution_result):
                    self._update_task_status(
                        task_id,
                        TaskStatus.WAITING_APPROVAL
                    )

                    self.pending_executions[execution_id] = {
                        "task_id": task_id,
                        "user_request": user_request,
                        "analysis": analysis,
                        "plan": current_plan,
                        "execution_history": execution_history,
                        "recovery_count": recovery_count
                    }

                    return {
                        "task": self.task_manager.get_task(task_id),
                        "status": "waiting_approval",
                        "execution_id": execution_id,
                        "analysis": analysis,
                        "plan": current_plan,
                        "execution_result": execution_result,
                        "execution_history": execution_history,
                        "message": (
                            "User approval is required before continuing."
                        )
                    }

                if self._has_blocked_step(execution_result):
                    self._update_task_status(
                        task_id,
                        TaskStatus.FAILED
                    )

                    return {
                        "task": self.task_manager.get_task(task_id),
                        "status": "failed",
                        "analysis": analysis,
                        "plan": current_plan,
                        "execution_result": execution_result,
                        "execution_history": execution_history,
                        "message": (
                            "Execution was blocked by permissions. "
                            "Automatic recovery was not attempted."
                        )
                    }

                if recovery_count >= self.max_replans:
                    print("\nCORTEX: Maximum recovery attempts reached.")
                    break

                if not self._can_attempt_recovery(execution_result):
                    print(
                        "\nCORTEX: This failure is not eligible "
                        "for automatic recovery."
                    )
                    break

                print("\nCORTEX: Analyzing execution failure...")
                print("\nCORTEX: Creating a revised execution plan...")

                revised_plan = create_replan(
                    user_goal=user_request,
                    previous_plan=current_plan,
                    execution_result=execution_result,
                    available_tools=available_tools
                )

                print("\n========== REVISED PLAN ==========")
                print(revised_plan)

                if revised_plan.get("missing_information"):
                    print(
                        "\nCORTEX: Recovery requires additional information."
                    )
                    break

                if not revised_plan.get("steps"):
                    print(
                        "\nCORTEX: No safe revised plan was generated."
                    )
                    break

                revised_tools = {
                    step.get("tool")
                    for step in revised_plan["steps"]
                }

                if not revised_tools.issubset(
                    self.recovery_safe_tools
                ):
                    print(
                        "\nCORTEX: Revised plan contains a tool "
                        "not approved for automatic recovery."
                    )
                    break

                current_plan = revised_plan
                recovery_count += 1

                print(
                    f"\nCORTEX: Starting recovery attempt "
                    f"{recovery_count}..."
                )

            if execution_result["status"] != "completed":
                self._update_task_status(
                    task_id,
                    TaskStatus.FAILED
                )

                self.task_manager.save_result(
                    task_id,
                    {
                        "attempts": execution_history,
                        "final_status": "incomplete"
                    }
                )

                return {
                    "task": self.task_manager.get_task(task_id),
                    "status": "failed",
                    "analysis": analysis,
                    "plan": current_plan,
                    "execution_result": execution_result,
                    "execution_history": execution_history,
                    "recovery_attempts": recovery_count,
                    "message": "CORTEX could not complete the task."
                }

            self.task_manager.save_result(
                task_id,
                {
                    "attempts": execution_history,
                    "final_status": "completed"
                }
            )

            self._update_task_status(
                task_id,
                TaskStatus.COMPLETED
            )

            print("\nCORTEX: All planned steps completed!")

            return {
                "task": self.task_manager.get_task(task_id),
                "status": "completed",
                "analysis": analysis,
                "plan": current_plan,
                "execution_result": execution_result,
                "execution_history": execution_history,
                "recovery_attempts": recovery_count
            }

        except Exception as error:
            self._update_task_status(
                task_id,
                TaskStatus.FAILED
            )

            return {
                "task": self.task_manager.get_task(task_id),
                "status": "failed",
                "message": str(error),
                "execution_history": execution_history
            }

    def resume_execution(
        self,
        execution_id,
        step_id,
        approved
    ):

        if (
            not isinstance(execution_id, str)
            or not execution_id.strip()
        ):
            raise ValueError("Invalid execution ID.")

        if not isinstance(approved, bool):
            raise ValueError("Approval decision must be a boolean.")

        execution_state = self.plan_executor.load_execution(
            execution_id
        )

        if execution_state is None:
            raise ValueError("Execution was not found.")

        execution_result = self.plan_executor.resume_plan(
            execution_state,
            step_id,
            approved
        )

        task_context = self.pending_executions.get(execution_id)

        if not approved:
            if task_context is not None:
                self._update_task_status(
                    task_context["task_id"],
                    TaskStatus.FAILED
                )

                self.pending_executions.pop(
                    execution_id,
                    None
                )

            return {
                "status": "rejected",
                "execution_id": execution_id,
                "execution_result": execution_result,
                "message": "The pending action was rejected."
            }

        if execution_result["status"] == "completed":
            if task_context is not None:
                task_id = task_context["task_id"]

                self.task_manager.save_result(
                    task_id,
                    {
                        "final_status": "completed",
                        "execution_result": execution_result
                    }
                )

                self._update_task_status(
                    task_id,
                    TaskStatus.COMPLETED
                )

                self.pending_executions.pop(
                    execution_id,
                    None
                )

            return {
                "status": "completed",
                "execution_id": execution_id,
                "execution_result": execution_result,
                "message": "CORTEX completed the resumed execution."
            }

        if self._has_approval_requirement(execution_result):
            return {
                "status": "waiting_approval",
                "execution_id": execution_id,
                "execution_result": execution_result,
                "message": "Another approval is required."
            }

        if task_context is not None:
            self._update_task_status(
                task_context["task_id"],
                TaskStatus.FAILED
            )

        return {
            "status": "incomplete",
            "execution_id": execution_id,
            "execution_result": execution_result,
            "message": "Resumed execution did not complete."
        }

    def get_task_history(self):
        return self.task_manager.get_all_tasks()
