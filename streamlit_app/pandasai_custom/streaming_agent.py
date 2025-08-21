import time
import traceback
from typing import Union
from pandasai.core.code_generation.base import CodeGenerator
from pandasai.core.prompts import get_chat_prompt_for_sql, BasePrompt
from pandasai.core.user_query import UserQuery

from pandasai.exceptions import CodeExecutionError

from pandasai.agent import Agent
import matplotlib.pyplot as plt


class StreamingCodeGenerator(CodeGenerator):
    def generate_code_stream(self, prompt: BasePrompt) -> str:
        """
        1) Invoke your LLM’s streaming API (must provide generate_code_stream)
        2) Yield each chunk as it comes
        3) Once done, clean & validate via the original logic
        """
        try:
            self._context.logger.log(f"Using Prompt: {prompt}")

            # import datetime
            #
            # now = datetime.datetime.now()
            # current_time = now.strftime("%H:%M:%S")
            # print("2.start streaming at: ", current_time)
            # Generate the code
            for i, chunk in enumerate(self._context.config.llm.stream(prompt, self._context)):
                # print(f"stream 2, index: {i}")
                yield chunk

        except Exception as e:
            error_message = f"An error occurred during code generation: {e}"
            stack_trace = traceback.format_exc()
            self._context.logger.log(error_message)
            self._context.logger.log(f"Stack Trace:\n{stack_trace}")
            raise e


class StreamingAgent(Agent):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # swap out the real code generator for ours
        self._code_generator = StreamingCodeGenerator(self._state)

    def generate_code_stream(self, query: Union[UserQuery, str], stream_handler=None):
        """Generate code using the LLM."""

        self._state.memory.add(str(query), is_user=True)

        self._state.logger.log("Generating new code...")

        prompt = get_chat_prompt_for_sql(self._state)

        full_response = ""
        for chunk in self._code_generator.generate_code_stream(prompt):
            full_response += chunk
            if stream_handler:
                stream_handler(chunk)

        self._state.last_prompt_used = prompt
        code = self._code_generator._context.config.llm._extract_code(full_response)
        code = self._code_generator.validate_and_clean_code(code)
        return code

    def streaming_chat(self, query: str, output_type=None, stream_handler=None):
        self.start_new_conversation()
        query = UserQuery(query)
        self._state.logger.log(f"Question: {query}")
        self._state.logger.log(f"Running PandaAI with {self._state.config.llm.type} LLM...")
        self._state.output_type = output_type
        try:
            self._state.assign_prompt_id()
            code = self.generate_code_stream(query, stream_handler)
            # Execute code with retries
            result = self.execute_with_retries(code)

            self._state.logger.log("Response generated successfully.")
            # Generate and return the final response
            return result

        except CodeExecutionError:
            return self._handle_exception(code)

    def generate_chart(self, chart_config, chart_path):
        """
        Generate and save a bar chart based on the provided configuration.

        config keys:
          - sql: str, the SQL query to execute
          - chart_path: str, file path to save the chart
          - x_col: str, DataFrame column for x-axis
          - y_col: str, DataFrame column for y-axis
          - xlabel: str, label for x-axis
          - ylabel: str, label for y-axis
          - title: str, chart title
          - color: str or list, bar color(s)
          - figsize: tuple, figure size (width, height)
          - rotation: int, degrees to rotate x-ticks (optional)
        """
        # Execute query
        df = self._execute_sql_query(chart_config['sql'])

        # Create chart
        plt.figure(figsize=chart_config.get('figsize', (10, 6)))
        plt.bar(df[chart_config['x_col']], df[chart_config['y_col']], color=chart_config.get('color', 'skyblue'))

        # Labels and title
        plt.xlabel(chart_config.get('xlabel', chart_config['x_col']))
        plt.ylabel(chart_config.get('ylabel', chart_config['y_col']))
        plt.title(chart_config.get('title', ''))

        # Rotate x-ticks if specified
        if chart_config.get('rotation'):
            plt.xticks(rotation=chart_config['rotation'], ha='right')

        plt.tight_layout()
        plt.savefig(chart_path)
        plt.close()
