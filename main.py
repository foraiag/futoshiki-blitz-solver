#!/usr/bin/env python3
"""Futoshiki Blitz solver, exact and stdlib-only.

Reads one batch from /input/<id>.in and writes solved grids to
/output/<id>.out; without /input it reads stdin and writes stdout.

Candidates live in per-cell bitmasks. Queue propagation removes
singletons from their row and column and pushes inequality bounds
through both cells; hidden singles run only on units a change touched;
branching picks the fewest-candidates cell, tie-broken by inequality
degree, copying the small mask list per branch. Dirty-unit hidden
singles are the big win on minimal-clue puzzles.
"""

import os
import sys

TABLES = {}


def tables(n):
    cached = TABLES.get(n)
    if cached:
        return cached
    full = (1 << n) - 1
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append(tuple(
                [r * n + cc for cc in range(n) if cc != c]
                + [rr * n + c for rr in range(n) if rr != r]))
    units = [tuple(r * n + c for c in range(n)) for r in range(n)]
    units += [tuple(r * n + c for r in range(n)) for c in range(n)]
    cell_units = [(r, n + c) for r in range(n) for c in range(n)]
    below = [0] + [(1 << (v - 1)) - 1 for v in range(1, n + 2)]
    above = [full ^ ((1 << v) - 1) for v in range(n + 2)]
    cached = (peers, units, cell_units, below, above, full)
    TABLES[n] = cached
    return cached


def solve_one(n, givens, inequalities):
    cells = n * n
    peers, units, cell_units, below, above, full = tables(n)
    less_than = [[] for _ in range(cells)]
    greater_than = [[] for _ in range(cells)]
    for a, b in inequalities:
        less_than[a].append(b)
        greater_than[b].append(a)
    degree = [len(less_than[i]) + len(greater_than[i]) for i in range(cells)]

    def search(domains, pending):
        while True:
            dirty_units = set()
            stack = pending
            while stack:
                i = stack.pop()
                domain = domains[i]
                if domain == 0:
                    return None
                dirty_units.update(cell_units[i])
                if domain & (domain - 1) == 0:
                    for peer in peers[i]:
                        if domains[peer] & domain:
                            domains[peer] &= ~domain
                            if domains[peer] == 0:
                                return None
                            stack.append(peer)
                current = domains[i]
                lowest = (current & -current).bit_length()
                highest = current.bit_length()
                for j in less_than[i]:
                    trimmed = domains[j] & above[lowest]
                    if trimmed != domains[j]:
                        if trimmed == 0:
                            return None
                        domains[j] = trimmed
                        stack.append(j)
                    trimmed = domains[i] & below[domains[j].bit_length()]
                    if trimmed != domains[i]:
                        if trimmed == 0:
                            return None
                        domains[i] = trimmed
                        stack.append(i)
                for j in greater_than[i]:
                    trimmed = domains[j] & below[highest]
                    if trimmed != domains[j]:
                        if trimmed == 0:
                            return None
                        domains[j] = trimmed
                        stack.append(j)
                    trimmed = domains[i] & above[
                        (domains[j] & -domains[j]).bit_length()]
                    if trimmed != domains[i]:
                        if trimmed == 0:
                            return None
                        domains[i] = trimmed
                        stack.append(i)
            changed = []
            for unit_index in dirty_units:
                once = twice = 0
                for i in units[unit_index]:
                    twice |= once & domains[i]
                    once |= domains[i]
                if once != full:
                    return None
                singles = once & ~twice
                if singles:
                    for i in units[unit_index]:
                        domain = domains[i]
                        if domain & (domain - 1) and domain & singles:
                            value = domain & singles
                            if value & (value - 1) == 0:
                                domains[i] = value
                                changed.append(i)
            if not changed:
                break
            pending = changed

        best = -1
        best_count = 99
        best_domain = 0
        for i in range(cells):
            count = domains[i].bit_count()
            if 1 < count < best_count or (
                    count == best_count and degree[i] > degree[best]):
                best, best_count, best_domain = i, count, domains[i]
        if best < 0:
            return domains
        remaining = best_domain
        while remaining:
            bit = remaining & -remaining
            remaining &= remaining - 1
            branch = domains[:]
            branch[best] = bit
            solved = search(branch, [best])
            if solved is not None:
                return solved
        return None

    domains = [full] * cells
    pending = []
    for i, given in enumerate(givens):
        if given:
            domains[i] = 1 << (given - 1)
            pending.append(i)
    for a, b in inequalities:
        pending.append(a)
        pending.append(b)
    solution = search(domains, pending)
    return [domain.bit_length() for domain in solution]


def parse(data):
    numbers = list(map(int, data.split()))
    puzzles = []
    index = 1
    for _ in range(numbers[0]):
        n, k = numbers[index], numbers[index + 1]
        index += 2
        givens = numbers[index:index + n * n]
        index += n * n
        inequalities = []
        for _ in range(k):
            r1, c1, r2, c2 = numbers[index:index + 4]
            index += 4
            inequalities.append((r1 * n + c1, r2 * n + c2))
        puzzles.append((n, givens, inequalities))
    return puzzles


def main():
    inputs = os.listdir('/input') if os.path.isdir('/input') else []
    if inputs:
        name = inputs[0]
        with open('/input/' + name, 'rb') as handle:
            data = handle.read()
    else:
        data = sys.stdin.buffer.read()
        name = 'stdin.out'
    lines = []
    for n, givens, inequalities in parse(data):
        solution = solve_one(n, givens, inequalities)
        for r in range(n):
            lines.append(' '.join(map(str, solution[r * n:(r + 1) * n])))
    text = '\n'.join(lines) + '\n'
    if inputs:
        os.makedirs('/output', exist_ok=True)
        with open('/output/' + name.rsplit('.', 1)[0] + '.out', 'w') as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)


if __name__ == '__main__':
    main()
