"""
Function-level code chunking service for RAG.

This module extracts functions from code and chunks them with proper context
(docstrings, type hints, surrounding code) for better refactoring suggestions.
"""

import ast
import re
from typing import List, Dict, Any, Optional
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CodeChunk:
    """Represents a chunk of code with metadata."""

    def __init__(
        self,
        code: str,
        chunk_type: str,  # 'function', 'class', 'module'
        name: str,
        start_line: int,
        end_line: int,
        language: str = "python",
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.code = code
        self.chunk_type = chunk_type
        self.name = name
        self.start_line = start_line
        self.end_line = end_line
        self.language = language
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk to dictionary for storage."""
        return {
            "code": self.code,
            "chunk_type": self.chunk_type,
            "name": self.name,
            "start_line": self.start_line,
            "end_line": self.end_line,
            "language": self.language,
            "metadata": self.metadata
        }


class RAGChunker:
    """
    Intelligent code chunker for RAG indexing.

    Extracts functions, classes, and methods from code while preserving
    context like docstrings, type hints, decorators, and surrounding imports.
    """

    def __init__(self):
        """Initialize RAG chunker."""
        logger.info("RAG chunker initialized")

    def chunk_code(
        self,
        code: str,
        language: str = "python",
        file_path: Optional[str] = None,
        include_context: bool = True
    ) -> List[CodeChunk]:
        """
        Chunk code into function-level pieces with context.

        Args:
            code: Source code to chunk
            language: Programming language
            file_path: Optional file path for metadata
            include_context: Include imports and module-level context

        Returns:
            List of CodeChunk objects
        """
        if language.lower() == "python":
            return self._chunk_python_code(code, file_path, include_context)
        elif language.lower() in ["javascript", "typescript"]:
            return self._chunk_javascript_code(code, file_path, include_context)
        else:
            # Fallback: chunk by line count
            return self._chunk_by_lines(code, language, file_path)

    def _chunk_python_code(
        self,
        code: str,
        file_path: Optional[str],
        include_context: bool
    ) -> List[CodeChunk]:
        """
        Chunk Python code by functions and classes.

        Preserves:
        - Function/method definitions with decorators
        - Docstrings
        - Type hints
        - Class context for methods
        - Module-level imports (if include_context=True)
        """
        chunks = []
        lines = code.split('\n')

        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            logger.error(f"Syntax error in Python code: {e}")
            return []

        # Extract module-level imports for context
        module_imports = []
        if include_context:
            module_imports = self._extract_imports(tree, lines)

        # Extract functions and classes
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                chunk = self._extract_function_chunk(
                    node,
                    lines,
                    module_imports,
                    file_path
                )
                if chunk:
                    chunks.append(chunk)

            elif isinstance(node, ast.ClassDef):
                chunk = self._extract_class_chunk(
                    node,
                    lines,
                    module_imports,
                    file_path
                )
                if chunk:
                    chunks.append(chunk)

        logger.info(f"Extracted {len(chunks)} chunks from Python code")
        return chunks

    def _extract_function_chunk(
        self,
        node: ast.FunctionDef,
        lines: List[str],
        module_imports: List[str],
        file_path: Optional[str]
    ) -> Optional[CodeChunk]:
        """Extract a function as a chunk with full context."""
        try:
            # Get function line range
            start_line = node.lineno - 1  # 0-indexed
            end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line + 10

            # Include decorators
            if node.decorator_list:
                first_decorator = node.decorator_list[0]
                start_line = first_decorator.lineno - 1

            # Extract function code
            function_code = '\n'.join(lines[start_line:end_line])

            # Build chunk with context
            chunk_code = function_code
            if module_imports:
                # Add relevant imports
                chunk_code = '\n'.join(module_imports) + '\n\n' + function_code

            # Extract metadata
            metadata = {
                "docstring": ast.get_docstring(node),
                "parameters": [arg.arg for arg in node.args.args],
                "decorators": [self._get_decorator_name(d) for d in node.decorator_list],
                "is_async": isinstance(node, ast.AsyncFunctionDef),
                "file_path": file_path,
                "has_return": self._has_return_statement(node),
                "complexity_estimate": self._estimate_complexity(node)
            }

            return CodeChunk(
                code=chunk_code,
                chunk_type="function",
                name=node.name,
                start_line=start_line + 1,  # 1-indexed for display
                end_line=end_line,
                language="python",
                metadata=metadata
            )

        except Exception as e:
            logger.warning(f"Failed to extract function chunk: {e}")
            return None

    def _extract_class_chunk(
        self,
        node: ast.ClassDef,
        lines: List[str],
        module_imports: List[str],
        file_path: Optional[str]
    ) -> Optional[CodeChunk]:
        """Extract a class as a chunk with full context."""
        try:
            start_line = node.lineno - 1
            end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line + 20

            # Include decorators
            if node.decorator_list:
                first_decorator = node.decorator_list[0]
                start_line = first_decorator.lineno - 1

            class_code = '\n'.join(lines[start_line:end_line])

            # Build chunk with context
            chunk_code = class_code
            if module_imports:
                chunk_code = '\n'.join(module_imports) + '\n\n' + class_code

            # Extract methods
            methods = [
                m.name for m in node.body
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]

            # Extract base classes
            base_classes = [
                self._get_base_class_name(base)
                for base in node.bases
            ]

            metadata = {
                "docstring": ast.get_docstring(node),
                "methods": methods,
                "base_classes": base_classes,
                "decorators": [self._get_decorator_name(d) for d in node.decorator_list],
                "file_path": file_path,
                "method_count": len(methods)
            }

            return CodeChunk(
                code=chunk_code,
                chunk_type="class",
                name=node.name,
                start_line=start_line + 1,
                end_line=end_line,
                language="python",
                metadata=metadata
            )

        except Exception as e:
            logger.warning(f"Failed to extract class chunk: {e}")
            return None

    def _extract_imports(
        self,
        tree: ast.AST,
        lines: List[str]
    ) -> List[str]:
        """Extract module-level import statements."""
        imports = []

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                if hasattr(node, 'lineno'):
                    import_line = lines[node.lineno - 1]
                    imports.append(import_line)

        return imports

    def _get_decorator_name(self, decorator: ast.expr) -> str:
        """Get decorator name from AST node."""
        if isinstance(decorator, ast.Name):
            return decorator.id
        elif isinstance(decorator, ast.Call):
            if isinstance(decorator.func, ast.Name):
                return decorator.func.id
        return "unknown"

    def _get_base_class_name(self, base: ast.expr) -> str:
        """Get base class name from AST node."""
        if isinstance(base, ast.Name):
            return base.id
        elif isinstance(base, ast.Attribute):
            return base.attr
        return "unknown"

    def _has_return_statement(self, node: ast.FunctionDef) -> bool:
        """Check if function has return statement."""
        for child in ast.walk(node):
            if isinstance(child, ast.Return):
                return True
        return False

    def _estimate_complexity(self, node: ast.FunctionDef) -> int:
        """Estimate cyclomatic complexity of function."""
        complexity = 1  # Base complexity

        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1

        return complexity

    def _chunk_javascript_code(
        self,
        code: str,
        file_path: Optional[str],
        include_context: bool
    ) -> List[CodeChunk]:
        """
        Chunk JavaScript/TypeScript code.

        Uses regex-based extraction since we don't have a JS AST parser.
        TODO: Integrate esprima or similar JS parser for better accuracy.
        """
        chunks = []
        lines = code.split('\n')

        # Regex to match function declarations
        function_pattern = r'^\s*(export\s+)?(async\s+)?(function\s+\w+|const\s+\w+\s*=\s*(?:async\s+)?\([^)]*\)\s*=>|class\s+\w+)'

        current_chunk_start = None
        current_chunk_name = None
        brace_count = 0

        for i, line in enumerate(lines):
            match = re.match(function_pattern, line)

            if match and current_chunk_start is None:
                # Start of a new function/class
                current_chunk_start = i
                current_chunk_name = self._extract_js_function_name(line)
                brace_count = line.count('{') - line.count('}')

            elif current_chunk_start is not None:
                brace_count += line.count('{') - line.count('}')

                if brace_count <= 0:
                    # End of function/class
                    chunk_code = '\n'.join(lines[current_chunk_start:i+1])

                    chunk = CodeChunk(
                        code=chunk_code,
                        chunk_type="function",
                        name=current_chunk_name or "anonymous",
                        start_line=current_chunk_start + 1,
                        end_line=i + 1,
                        language="javascript",
                        metadata={"file_path": file_path}
                    )
                    chunks.append(chunk)

                    current_chunk_start = None
                    current_chunk_name = None
                    brace_count = 0

        logger.info(f"Extracted {len(chunks)} chunks from JavaScript code")
        return chunks

    def _extract_js_function_name(self, line: str) -> str:
        """Extract function name from JavaScript line."""
        # Try to extract name from various patterns
        patterns = [
            r'function\s+(\w+)',
            r'const\s+(\w+)\s*=',
            r'class\s+(\w+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, line)
            if match:
                return match.group(1)

        return "anonymous"

    def _chunk_by_lines(
        self,
        code: str,
        language: str,
        file_path: Optional[str],
        max_lines: int = 50
    ) -> List[CodeChunk]:
        """
        Fallback: chunk code by line count.

        Used for languages without specific parsers.
        """
        lines = code.split('\n')
        chunks = []

        for i in range(0, len(lines), max_lines):
            chunk_lines = lines[i:i+max_lines]
            chunk_code = '\n'.join(chunk_lines)

            chunk = CodeChunk(
                code=chunk_code,
                chunk_type="snippet",
                name=f"chunk_{i//max_lines + 1}",
                start_line=i + 1,
                end_line=min(i + max_lines, len(lines)),
                language=language,
                metadata={"file_path": file_path}
            )
            chunks.append(chunk)

        return chunks

    def build_searchable_text(self, chunk: CodeChunk) -> str:
        """
        Build searchable text for vector embedding.

        Combines code, docstring, metadata for better retrieval.
        """
        parts = []

        # Add chunk type and name
        parts.append(f"{chunk.chunk_type}: {chunk.name}")

        # Add docstring if available
        if chunk.metadata.get("docstring"):
            parts.append(f"Description: {chunk.metadata['docstring']}")

        # Add code
        parts.append(f"Code:\n```{chunk.language}\n{chunk.code}\n```")

        # Add relevant metadata
        if chunk.metadata.get("parameters"):
            parts.append(f"Parameters: {', '.join(chunk.metadata['parameters'])}")

        if chunk.metadata.get("methods"):
            parts.append(f"Methods: {', '.join(chunk.metadata['methods'])}")

        return "\n\n".join(parts)
