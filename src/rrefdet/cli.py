from __future__ import annotations

import argparse
import re
import sys
from fractions import Fraction
from typing import List, Tuple

_TOKEN_SEP = re.compile(r"[,\s]+")


def parse_dim(s: str) -> Tuple[int, int]:
    s = s.strip().lower()
    if "x" in s:
        a, b = s.split("x", 1)
        m, n = int(a), int(b)
    else:
        m = n = int(s)
    if m <= 0 or n <= 0:
        raise ValueError("dimension must be positive, e.g. 3x3")
    return m, n


def parse_row(row_str: str, n: int) -> List[Fraction]:
    s = row_str.strip()
    if not s:
        raise ValueError("empty row")

    # With separators: support multi-digit / negatives / fractions (e.g. "10 -2 3/4")
    if any(ch in s for ch in " ,\t"):
        toks = [t for t in _TOKEN_SEP.split(s) if t]
    else:
        # No separators: treat as digits like "123" -> [1,2,3]
        if not s.isdigit():
            raise ValueError("row like '123' must be all digits; use spaces for negatives/multi-digit numbers.")
        toks = list(s)

    if len(toks) != n:
        raise ValueError(f"expected {n} entries, got {len(toks)}")
    return [Fraction(t) for t in toks]


def read_matrix(m: int, n: int) -> List[List[Fraction]]:
    mat: List[List[Fraction]] = []
    print(f"Enter {m} rows. Examples: 123  or  1 2 3  or  10 -2 3/4")
    for i in range(m):
        while True:
            s = input(f"row {i+1}/{m}: ")
            try:
                mat.append(parse_row(s, n))
                break
            except Exception as e:
                print(f"  ❌ {e}  (try again)")
    return mat


def fmt(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def print_matrix(mat: List[List[Fraction]]) -> None:
    if not mat:
        print("[]")
        return
    m, n = len(mat), len(mat[0])
    cols = [[fmt(mat[i][j]) for i in range(m)] for j in range(n)]
    w = [max(len(v) for v in col) for col in cols]
    for i in range(m):
        row = [fmt(mat[i][j]).rjust(w[j]) for j in range(n)]
        print("[ " + "  ".join(row) + " ]")


def rref(mat: List[List[Fraction]]) -> Tuple[List[List[Fraction]], List[int], int]:
    A = [row[:] for row in mat]
    m, n = len(A), len(A[0])
    pivots: List[int] = []
    r = 0
    for c in range(n):
        p = None
        for i in range(r, m):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        if p != r:
            A[r], A[p] = A[p], A[r]

        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]

        for i in range(m):
            if i == r:
                continue
            factor = A[i][c]
            if factor != 0:
                A[i] = [A[i][j] - factor * A[r][j] for j in range(n)]

        pivots.append(c)
        r += 1
        if r == m:
            break

    for i in range(m):
        for j in range(n):
            if A[i][j] == 0:
                A[i][j] = Fraction(0)

    return A, pivots, len(pivots)


def determinant(mat: List[List[Fraction]]) -> Fraction:
    n = len(mat)
    A = [row[:] for row in mat]
    det = Fraction(1)
    sign = 1
    for col in range(n):
        p = None
        for r in range(col, n):
            if A[r][col] != 0:
                p = r
                break
        if p is None:
            return Fraction(0)
        if p != col:
            A[col], A[p] = A[p], A[col]
            sign *= -1

        pv = A[col][col]
        det *= pv

        for r in range(col + 1, n):
            if A[r][col] == 0:
                continue
            factor = A[r][col] / pv
            for c in range(col, n):
                A[r][c] -= factor * A[col][c]
    return det * sign


def _run_rref(dim: str) -> int:
    m, n = parse_dim(dim)
    M = read_matrix(m, n)
    R, piv, rank = rref(M)
    print("\nRREF:")
    print_matrix(R)
    print(f"\nrank = {rank}")
    print(f"pivot columns (0-based) = {piv}")
    return 0


def _run_det(dim: str) -> int:
    m, n = parse_dim(dim)
    if m != n:
        print("❌ det requires a square matrix (nxn).", file=sys.stderr)
        return 2
    M = read_matrix(m, n)
    d = determinant(M)
    print(f"\ndet = {fmt(d)}")
    return 0


def main_rref() -> None:
    p = argparse.ArgumentParser(prog="rref", description="Interactive RREF (exact fractions).")
    p.add_argument("dim", help="e.g. 3x3, 3x4, or 3 (meaning 3x3)")
    args = p.parse_args()
    raise SystemExit(_run_rref(args.dim))


def main_det() -> None:
    p = argparse.ArgumentParser(prog="det", description="Interactive determinant (exact fractions).")
    p.add_argument("dim", help="e.g. 4x4 or 4 (meaning 4x4)")
    args = p.parse_args()
    raise SystemExit(_run_det(args.dim))
