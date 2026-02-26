# Prompts package
from .customer_roles import (
    get_role_prompt,
    ROLE_DEFINITIONS,
    get_role_info
)
from .sales_stages import (
    get_stage_prompt,
    STAGE_DEFINITIONS,
    detect_sales_stage
)
from .reasoning import (
    COT_REASONING_PROMPT,
    TOT_BRANCHING_PROMPT
)

__all__ = [
    'get_role_prompt',
    'ROLE_DEFINITIONS',
    'get_role_info',
    'get_stage_prompt',
    'STAGE_DEFINITIONS',
    'detect_sales_stage',
    'COT_REASONING_PROMPT',
    'TOT_BRANCHING_PROMPT'
]
