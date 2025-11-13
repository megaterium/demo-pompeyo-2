"""
✏️ DEVELOPER CODE - IMPLEMENT YOUR BUSINESS LOGIC HERE

This file contains the business logic for your Lambda function.
You should implement the process_request() method with your custom logic.

The handler.py file is infrastructure code and should NOT be modified.
"""

import json
import logging
from typing import Dict, Any, Optional
from chask_foundation.backend.models import OrchestrationEvent

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class FunctionBackend:
    """
    Backend class containing business logic for DemoPompeyo2Fn.

    This class contains ONLY business logic - no infrastructure concerns.

    Developers implement the process_request() method to:
    - Extract parameters using helper methods
    - Perform business logic
    - Return result strings

    The handler (infrastructure code) automatically:
    - Sends responses to the orchestrator
    - Preserves test flags
    - Handles errors and exceptions
    - Frees the agent
    """

    def __init__(self, orchestration_event: OrchestrationEvent):
        """
        Initialize backend with orchestration event.

        Args:
            orchestration_event: The orchestration event containing all request data
        """
        self.orchestration_event = orchestration_event
        logger.info(f"Initialized FunctionBackend for org: {orchestration_event.organization.organization_id}")

    def process_request(self) -> str:
        """
        ✏️ IMPLEMENT YOUR BUSINESS LOGIC HERE

        This method is called by the handler to process the function request.
        Extract parameters, perform your business logic, and return a result string.

        The handler automatically:
        - Catches any exceptions you raise
        - Sends responses to the orchestrator (both success and error)
        - Preserves test flags (is_test, is_node_test)
        - Frees the agent even if your code crashes

        Returns:
            String result to display to the user (handler will send it to orchestrator)

        Raises:
            Exception: Any exception will be caught by handler and sent as error response
        """
        # Extract parameters from tool call
        tool_args = self._extract_tool_args()

        # Get required parameters
        action = tool_args.get("action")
        if not action:
            error_msg = "Missing required parameter: action"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Get optional parameters
        verbose = tool_args.get("verbose", False)

        if verbose:
            logger.info(f"Organization ID: {self.orchestration_event.organization.organization_id}")
            logger.info(f"Action: {action}")
            logger.info(f"Tool arguments: {json.dumps(tool_args)}")

        # TODO: Implement your function logic here
        # Example:
        # - Validate input parameters
        # - Access Chask APIs using self.orchestration_event.access_token
        # - Perform business logic
        # - Query databases (using foundationMinimal layer)
        # - Call external services
        # - Process data

        # Example result
        result_message = f"Successfully executed action: {action}"

        logger.info(f"Function completed successfully: {result_message}")

        # Return result - handler will send it to orchestrator
        return result_message

    def _extract_tool_args(self) -> Dict[str, Any]:
        """
        Extract tool call arguments from orchestration event.

        Returns:
            Dictionary of tool call arguments
        """
        extra_params = self.orchestration_event.extra_params or {}
        tool_calls = extra_params.get("tool_calls", [])

        if not tool_calls:
            logger.warning("No tool calls found in orchestration event")
            return {}

        # Get first tool call and return its arguments
        tool_call = tool_calls[0]
        return tool_call.get("args", {})

    def _extract_widget_params(self, param_names: list) -> Dict[str, Any]:
        """
        Extract widget parameters supporting both production and test formats.

        This helper handles two widget data formats:
        - Production: {"widgets": [{"name": "param", "value": "val"}]}
        - Test: {"param": "val"}

        Args:
            param_names: List of parameter names to extract

        Returns:
            Dictionary with extracted parameter values

        Example:
            params = self._extract_widget_params(["api_token", "api_url"])
            api_token = params["api_token"]
        """
        widget_data = self.orchestration_event.extra_params.get("widget_data", {})

        # Try nested widgets array first (production format)
        widgets = widget_data.get("widgets", [])
        widget_values = {w.get("name"): w.get("value") for w in widgets}

        # Extract params with fallback to direct access (test format)
        result = {}
        for param_name in param_names:
            result[param_name] = widget_values.get(param_name) or widget_data.get(param_name)

        return result
