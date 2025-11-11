/**
 * Simple detector for Python function implementation changes
 * Heuristic: if a function that previously had an empty or trivial body
 * (e.g., 'pass' or one-liner) now has a non-trivial body, we consider it implemented.
 */

export class FunctionChangeDetector {
  /**
   * Detects if any Python function transitioned from trivial to non-trivial.
   */
  public static hasNewImplementations(prev?: string, curr?: string): boolean {
    if (!prev || !curr) return false;
    try {
      const prevMap = this.extractFunctionBodyLineCounts(prev);
      const currMap = this.extractFunctionBodyLineCounts(curr);

      for (const [name, currCount] of currMap.entries()) {
        const prevCount = prevMap.get(name) ?? 0;
        // Trivial <= 1 non-empty, non-comment line; implemented >= 2
        if (prevCount <= 1 && currCount >= 2) {
          return true;
        }
      }
      return false;
    } catch {
      return false;
    }
  }

  private static extractFunctionBodyLineCounts(src: string): Map<string, number> {
    const lines = src.split(/\r?\n/);
    const map = new Map<string, number>();
    const defRegex = /^\s*def\s+([a-zA-Z_][\w]*)\s*\(.*\)\s*:\s*(#.*)?$/;

    let i = 0;
    while (i < lines.length) {
      const m = lines[i].match(defRegex);
      if (!m) { i++; continue; }
      const name = m[1];
      const defIndent = this.leadingSpaces(lines[i]);
      i++;
      let bodyCount = 0;
      // Iterate indented block
      while (i < lines.length) {
        const line = lines[i];
        const indent = this.leadingSpaces(line);
        if (line.trim() === '' || line.trim().startsWith('#')) { i++; continue; }
        if (indent <= defIndent) break; // end of function body
        const trimmed = line.trim();
        if (trimmed !== 'pass' && trimmed !== '...') {
          bodyCount++;
        }
        i++;
      }
      map.set(name, bodyCount);
    }
    return map;
  }

  private static leadingSpaces(s: string): number {
    const m = s.match(/^(\s*)/);
    return m ? m[1].length : 0;
  }
}

