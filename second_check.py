"""Second check for "The union of two intersecting strictly informative groves is a grove" (Dylan Ireland, 2026).

Usage: python3 second_check.py    (Python 3.8 or later, no packages). The last line has to be CONFIRMED.

This program shares no code with verify.py. Taxa are numbers, taxon sets are frozensets, a tree ab|c is the
pair (frozenset({a, b}), c). A set of such trees is tested with the algorithm of Aho, Sagiv, Szymanski and Ullman.
  1. Theorem 1.3 and Lemma 4.1(d): the classes, found by counting only, against resolvability, found with trees.
  2. Lemma 3.1 and Proposition 3.2: the pairs p(e), built as in the proof, and the resolved sets of three taxa.
  3. Theorem 1.2 on up to 9 taxa, with the classes.
"""
import itertools
import random
import time

rng = random.Random(1104)


def need(condition, text):
    if not condition:
        raise SystemExit("ERROR: " + text)


# ---------- trees ----------

def all_trees(leaves):
    """All rooted binary trees as nested pairs."""
    if len(leaves) == 1:
        yield leaves[0]
        return
    head, tail = leaves[0], leaves[1:]
    for k in range(len(tail)):
        for part in itertools.combinations(tail, k):
            rest = tuple(t for t in tail if t not in part)
            for left in all_trees((head,) + part):
                for right in all_trees(rest):
                    yield (left, right)


def three_leaf_trees(tree):
    """The trees that a tree induces on three leaves: {set of three taxa: (pair, single)}."""
    result = {}

    def leaves(t):
        if not isinstance(t, tuple):
            return [t]
        a, b = leaves(t[0]), leaves(t[1])
        for inner, outer in ((a, b), (b, a)):
            for pair in itertools.combinations(inner, 2):
                for single in outer:
                    result[frozenset(pair + (single,))] = (frozenset(pair), single)
        return a + b

    leaves(tree)
    return result


def components(vertices, edges):
    left, out = set(vertices), []
    neighbours = {v: set() for v in vertices}
    for edge in edges:
        a, b = edge
        neighbours[a].add(b)
        neighbours[b].add(a)
    while left:
        stack, seen = [left.pop()], set()
        while stack:
            v = stack.pop()
            seen.add(v)
            stack.extend(neighbours[v] - seen)
        left -= seen
        out.append(frozenset(seen))
    return out


def graph(trees, d):
    return components(d, [pair for pair, single in trees if single in d and pair <= d])


def displayable(trees, d):
    """Is there a tree on d that displays all given trees? (Lemma 2.1(a), used recursively.)"""
    if len(d) < 3:
        return True
    parts = graph(trees, d)
    return len(parts) > 1 and all(displayable([t for t in trees if t[1] in p and t[0] <= p], p) for p in parts)


def implied(trees, d, three):
    """Do all trees on d that display the given ones induce the same tree on the three taxa?"""
    return sum(displayable(trees + [(three - {c}, c)], d) for c in three) == 1


# ---------- counting ----------

def taxa_of(q):
    return frozenset().union(*q)


def is_thin(q):
    return all(len(taxa_of(s)) >= k + 2 for k in range(1, len(q) + 1) for s in itertools.combinations(q, k))


def triples_of(family):
    return [frozenset(c) for x in family for c in itertools.combinations(sorted(x), 3)]


def classes(family):
    basis, triples = [], sorted(set(triples_of(family)), key=sorted)
    rng.shuffle(triples)
    for e in triples:
        # it is enough to test the subsets that contain the new element
        if all(len(taxa_of(s + (e,))) >= k + 3 for k in range(1, len(basis) + 1)
               for s in itertools.combinations(basis, k)):
            basis.append(e)
    tight = [taxa_of(s) for k in range(1, len(basis) + 1) for s in itertools.combinations(basis, k)
             if len(taxa_of(s)) == k + 2]
    return {v for v in tight if not any(v < w for w in tight)}


# ---------- the pairs of Lemma 3.1 ----------

def choose_pairs(q, x, z):
    """Shrink the sets one element at a time as long as condition (3.1) holds, as in the proof."""
    family = [frozenset((x, z))] + list(q)

    def good(f):
        return all(len(taxa_of(s)) >= k + 1 for k in range(1, len(f) + 1) for s in itertools.combinations(f, k))

    need(good(family), "condition (3.1) at the start")
    for i in range(1, len(family)):
        for p in sorted(family[i]):
            smaller = family[:i] + [family[i] - {p}] + family[i + 1:]
            if len(family[i]) == 3 and good(smaller):
                family = smaller
        need(len(family[i]) == 2, "a set of three elements could not be made smaller")
    return family[1:]


def random_tight(n):
    """A random tight set with taxa 1..n."""
    while True:
        q, pool = [], [frozenset(c) for c in itertools.combinations(range(1, n + 1), 3)]
        rng.shuffle(pool)
        for e in pool:
            if len(q) == n - 2:
                break
            if all(len(taxa_of(s + (e,))) >= k + 3 for k in range(1, len(q) + 1) for s in itertools.combinations(q, k)):
                q.append(e)
        if len(q) == n - 2 and len(taxa_of(q)) == n:
            return q


def part_one():
    for n, samples in ((5, 1500), (6, 500)):
        everything = frozenset(range(1, n + 1))
        trees = [three_leaf_trees(t) for t in all_trees(tuple(range(1, n + 1)))]
        found = {}
        for _ in range(samples):
            family = {frozenset(rng.sample(sorted(everything), rng.choice((2, 3, 3, 3, 4)))) for _ in range(rng.randint(2, 6))}
            e = sorted(set(triples_of(family)), key=sorted)
            good, seen = set(e), set()
            open_sets = {frozenset(c) for c in itertools.combinations(everything, 3)} - good
            for t in trees:
                r = [t[s] for s in e]
                key = tuple(c for pair, c in r)
                if key in seen:
                    continue
                seen.add(key)
                for three in list(open_sets):
                    if implied(r, everything, three):
                        good.add(three)
                        open_sets.discard(three)
                if not open_sets:
                    break
            v = classes(family)
            need(v == classes(family), "the classes depend on the order")
            by_counting = {frozenset(c) for w in v for c in itertools.combinations(w, 3)}
            need(good == by_counting, "Theorem 1.3 for %r" % [sorted(x) for x in family])
            need(all(len(a & b) < 2 for a, b in itertools.combinations(v, 2)), "Lemma 4.1(a)")
            found[len(v)] = found.get(len(v), 0) + 1
        print("%d taxa, %d trees: %d random families agree with Theorem 1.3, by the number of classes: %s"
              % (n, len(trees), samples, sorted(found.items())))


def part_two():
    tested = 0
    for n, samples in ((3, 3), (4, 20), (5, 60), (6, 80), (7, 60), (8, 25)):
        for _ in range(samples):
            q = random_tight(n)
            d = taxa_of(q)
            x, z = rng.sample(sorted(d), 2)
            pairs = choose_pairs(q, x, z)
            parts = components(d, pairs)
            need(len(parts) == 2 and not any(x in c and z in c for c in parts), "Lemma 3.1")
            r = [(p, min(e - p)) for p, e in zip(pairs, q)]
            need(displayable(r, d), "Lemma 2.2")
            for three in itertools.combinations(sorted(d), 3):
                if all(c & set(three) for c in parts):
                    need(implied(r, d, frozenset(three)), "Proposition 3.2")
            # Lemma 2.2: every other choice of trees can be displayed too
            for _ in range(5):
                other = [(e - {c}, c) for e in q for c in [rng.choice(sorted(e))]]
                need(displayable(other, d), "Lemma 2.2 for a random choice")
            tested += 1
    print("Lemmas 2.2 and 3.1 and Proposition 3.2: %d random tight sets with 3 to 8 taxa" % tested)


def random_strict(taxa, members):
    """A random strictly informative grove by Theorem 1.4."""
    while True:
        family = [frozenset(rng.sample(taxa, rng.choice((3, 3, 4)))) for _ in range(members)]
        own = all(x - taxa_of([y for j, y in enumerate(family) if j != i]) for i, x in enumerate(family))
        if own and classes(family) == {taxa_of(family)}:
            return family


def part_three():
    count = {}
    for _ in range(1500):
        first = random_strict(range(1, 8), rng.randint(2, 3))
        second = random_strict(range(3, 10), rng.randint(2, 3))
        common = len(taxa_of(first) & taxa_of(second))
        whole = taxa_of(first + second)
        v = classes(first + second)
        if common >= 2:
            need(v == {whole}, "Theorem 1.2 for %r and %r" % (first, second))
        else:
            need(v == {taxa_of(first), taxa_of(second)}, "two groves with %d common taxa" % common)
        count[common] = count.get(common, 0) + 1
    print("pairs of random strictly informative groves on 9 taxa, by the number of common taxa:", sorted(count.items()))


start = time.time()
part_one()
part_two()
part_three()
print("time: %.1f seconds" % (time.time() - start))
print("CONFIRMED")
