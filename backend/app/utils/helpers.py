"""
Helper utility functions for the Beacon application.

This module provides common utility functions used throughout
the application.
"""

import hashlib
import re
import secrets
from typing import Any, Dict, List, Optional
from datetime import datetime
import json
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.services.firestore_service import FirestoreService


def generate_hash(content: str, algorithm: str = "sha256") -> str:
    """
    Generate hash of content.

    Args:
        content: Content to hash
        algorithm: Hash algorithm to use (default: sha256)

    Returns:
        Hexadecimal hash string
    """
    hash_obj = hashlib.new(algorithm)
    hash_obj.update(content.encode('utf-8'))
    return hash_obj.hexdigest()


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing/replacing invalid characters.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    # Remove or replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)

    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip('. ')

    # Limit length
    max_length = 255
    if len(sanitized) > max_length:
        name, ext = sanitized.rsplit('.', 1) if '.' in sanitized else (sanitized, '')
        sanitized = name[:max_length - len(ext) - 1] + '.' + ext if ext else name[:max_length]

    return sanitized


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate string to maximum length with suffix.

    Args:
        text: Text to truncate
        max_length: Maximum length (default: 100)
        suffix: Suffix to add when truncated (default: "...")

    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix


def extract_code_blocks(text: str) -> List[Dict[str, str]]:
    """
    Extract code blocks from markdown text.

    Args:
        text: Markdown text containing code blocks

    Returns:
        List of dictionaries with 'language' and 'code' keys
    """
    code_blocks = []

    # Pattern for markdown code blocks
    pattern = r'```(\w+)?\n(.*?)```'

    matches = re.finditer(pattern, text, re.DOTALL)

    for match in matches:
        language = match.group(1) or 'text'
        code = match.group(2).strip()

        code_blocks.append({
            'language': language,
            'code': code
        })

    return code_blocks


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.

    Args:
        seconds: Duration in seconds

    Returns:
        Formatted duration string
    """
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def format_bytes(bytes_size: int) -> str:
    """
    Format bytes to human-readable size.

    Args:
        bytes_size: Size in bytes

    Returns:
        Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0

    return f"{bytes_size:.2f} PB"


def deep_merge(dict1: Dict[Any, Any], dict2: Dict[Any, Any]) -> Dict[Any, Any]:
    """
    Deep merge two dictionaries.

    Args:
        dict1: First dictionary
        dict2: Second dictionary (takes precedence)

    Returns:
        Merged dictionary
    """
    result = dict1.copy()

    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value

    return result


def validate_language(language: str) -> bool:
    """
    Validate if language is supported.

    Args:
        language: Programming language name

    Returns:
        True if language is supported
    """
    supported_languages = {
        'python', 'javascript', 'typescript', 'java',
        'cpp', 'c++', 'csharp', 'c#', 'go', 'rust'
    }

    return language.lower() in supported_languages


def parse_json_safe(json_str: str, default: Any = None) -> Any:
    """
    Safely parse JSON string with fallback.

    Args:
        json_str: JSON string to parse
        default: Default value if parsing fails

    Returns:
        Parsed JSON or default value
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default


def get_timestamp() -> str:
    """
    Get current timestamp in ISO format.

    Returns:
        ISO format timestamp string
    """
    return datetime.utcnow().isoformat() + 'Z'


def calculate_similarity_ratio(str1: str, str2: str) -> float:
    """
    Calculate similarity ratio between two strings.

    Uses simple character-based comparison.

    Args:
        str1: First string
        str2: Second string

    Returns:
        Similarity ratio between 0.0 and 1.0
    """
    if not str1 and not str2:
        return 1.0
    if not str1 or not str2:
        return 0.0

    # Convert to sets of characters
    set1 = set(str1)
    set2 = set(str2)

    # Calculate Jaccard similarity
    intersection = len(set1 & set2)
    union = len(set1 | set2)

    return intersection / union if union > 0 else 0.0


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """
    Split text into overlapping chunks.

    Useful for processing large text documents.

    Args:
        text: Text to chunk
        chunk_size: Size of each chunk
        overlap: Overlap between chunks

    Returns:
        List of text chunks
    """
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap

    return chunks


def is_valid_code(code: str, language: str = "python") -> bool:
    """
    Basic validation to check if code is syntactically valid.

    Args:
        code: Source code
        language: Programming language

    Returns:
        True if code appears valid
    """
    if not code or not code.strip():
        return False

    # Language-specific basic checks
    if language.lower() == "python":
        try:
            import ast
            ast.parse(code)
            return True
        except SyntaxError:
            return False

    # For other languages, just check it's not empty
    return True


def calculate_improvement(
    before_value: float,
    after_value: float,
    metric_type: str = "execution_time"
) -> float:
    """
    Calculate percentage improvement between two values.

    Args:
        before_value: The original value
        after_value: The new value
        metric_type: Type of metric ('execution_time', 'memory', 'complexity', etc.)
                     For execution_time and memory, lower is better
                     For other metrics, higher is better

    Returns:
        Percentage improvement (positive means improvement, negative means degradation)

    Examples:
        >>> calculate_improvement(100, 50, 'execution_time')
        50.0  # 50% improvement (faster)

        >>> calculate_improvement(50, 100, 'execution_time')
        -100.0  # 100% degradation (slower)

        >>> calculate_improvement(50, 75, 'coverage')
        50.0  # 50% improvement (better coverage)
    """
    if before_value == 0:
        # Avoid division by zero
        if after_value == 0:
            return 0.0
        # If before was 0 and after is positive, that's infinite improvement
        # Return a capped value
        return 100.0 if after_value > 0 else -100.0

    # Calculate percentage change
    change = ((before_value - after_value) / before_value) * 100

    # For metrics where lower is better (execution_time, memory)
    if metric_type.lower() in ['execution_time', 'memory', 'memory_usage', 'time']:
        return change

    # For metrics where higher is better (coverage, score, etc.)
    return -change


def calculate_complexity_improvement(
    before_complexity: Dict[str, Any],
    after_complexity: Dict[str, Any]
) -> Dict[str, float]:
    """
    Calculate improvement in code complexity metrics.

    Args:
        before_complexity: Dict with complexity metrics (cyclomatic, cognitive, lines, etc.)
        after_complexity: Dict with complexity metrics

    Returns:
        Dict with improvement percentages for each metric

    Example:
        >>> before = {'cyclomatic': 15, 'cognitive': 20, 'lines': 100}
        >>> after = {'cyclomatic': 10, 'cognitive': 12, 'lines': 85}
        >>> calculate_complexity_improvement(before, after)
        {'cyclomatic': 33.33, 'cognitive': 40.0, 'lines': 15.0, 'overall': 29.44}
    """
    improvements = {}

    # Common complexity metrics (lower is better)
    metrics = ['cyclomatic', 'cognitive', 'lines', 'nesting_depth', 'parameters']

    total_improvement = 0.0
    count = 0

    for metric in metrics:
        if metric in before_complexity and metric in after_complexity:
            before_val = before_complexity[metric]
            after_val = after_complexity[metric]

            improvement = calculate_improvement(
                before_val,
                after_val,
                metric_type='execution_time'  # Lower is better
            )

            improvements[metric] = round(improvement, 2)
            total_improvement += improvement
            count += 1

    # Calculate overall improvement
    if count > 0:
        improvements['overall'] = round(total_improvement / count, 2)
    else:
        improvements['overall'] = 0.0

    return improvements


def log_event(
    db: 'FirestoreService',
    event_type: str,
    user_id: Optional[str] = None,
    project_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None
):
    """
    Log a system event to the database.

    Args:
        db: Database session
        event_type: Type of event (e.g., 'refactor', 'login', 'error', 'benchmark')
        user_id: Optional user ID associated with the event
        project_id: Optional project ID associated with the event
        details: Optional dict with additional event details

    Returns:
        The created event ID or None if logging fails

    Example:
        >>> log_event(
        ...     db,
        ...     event_type='refactor',
        ...     user_id='user_123',
        ...     project_id='proj_456',
        ...     details={'file': 'app.py', 'improvement': 25.5}
        ... )
    """
    try:
        # Firestore-backed event logging (TODO: add store method in service if needed)
        from app.utils.logger import get_logger
        logger = get_logger(__name__)

        try:
            collection = db.collections['system_events'] if hasattr(db, 'collections') else 'system_events'
            event_id = f"event_{secrets.token_urlsafe(16)}"
            # Best-effort write
            db.db.collection(collection).document(event_id).set({
                'id': event_id,
                'event_type': event_type,
                'user_id': user_id,
                'project_id': project_id,
                'details': details or {},
                'created_at': datetime.utcnow().isoformat()
            })
            logger.debug(f"Logged event: {event_type} (user: {user_id}, project: {project_id})")
            return event_id
        except Exception as e:
            logger.error(f"Failed to log event: {e}", exc_info=True)
            return None

    except Exception as e:
        # Import logger here
        from app.utils.logger import get_logger
        logger = get_logger(__name__)

        logger.error(f"Failed to log event: {e}", exc_info=True)
        # Don't raise exception for logging failures
        return None


def parse_language_from_filename(filename: str) -> str:
    """
    Parse programming language from filename extension.

    Args:
        filename: Name of the file

    Returns:
        Language name (e.g., 'python', 'javascript', 'java')
    """
    extension_map = {
        '.py': 'python',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.tsx': 'typescript',
        '.jsx': 'javascript',
        '.java': 'java',
        '.cpp': 'cpp',
        '.c': 'c',
        '.cs': 'csharp',
        '.go': 'go',
        '.rb': 'ruby',
        '.php': 'php',
        '.swift': 'swift',
        '.kt': 'kotlin',
        '.rs': 'rust',
        '.scala': 'scala',
        '.r': 'r',
        '.m': 'objective-c',
        '.sql': 'sql',
        '.sh': 'bash',
        '.html': 'html',
        '.css': 'css',
        '.scss': 'scss',
        '.sass': 'sass',
        '.vue': 'vue',
        '.json': 'json',
        '.xml': 'xml',
        '.yaml': 'yaml',
        '.yml': 'yaml',
        '.md': 'markdown',
    }

    # Get file extension
    ext = '.' + filename.split('.')[-1] if '.' in filename else ''

    return extension_map.get(ext.lower(), 'unknown')
