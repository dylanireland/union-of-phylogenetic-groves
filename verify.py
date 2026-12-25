# Checks for "The union of two intersecting strictly informative groves is a grove" (Dylan Ireland, 2026).
# Usage: python3 verify.py      (Python 3.8 or later, no packages). The last line has to be CONFIRMED.
#
# This program follows the definitions literally. It lists all rooted binary trees with leaves 1..n, puts trees
# together that induce the same tree on every member of a family (these are the supertrees of one topology
# assignment), and calls three taxa resolvable if in one of these groups all trees agree on them.
# Then it goes through all partitions of a family.
#
# A set of taxa is a number whose bits are the taxa. The sets of three taxa are numbered, and a set of such sets
# is a number that has bit 2*i for the i-th of them. The tree that T induces on the i-th set is stored in the
# bits 2*i and 2*i+1 of one number for T.
import random
import sys
import time
from itertools import combinations

START = time.time()
COMMON_TAXA = 2  # Theorem 1.2: two common taxa are enough (with 1 the program must stop with an error)


def fail(text):
    print("ERROR:", text)
    sys.exit(1)


def bits(*taxa):
    return sum(1 << (t - 1) for t in taxa)


def show(family):
    return "{" + ", ".join("".join(str(i + 1) for i in range(12) if x >> i & 1) for x in family) + "}"


class Trees:
    """All trees with leaves 1..n and the test of resolvability by definition."""

    def __init__(self, n):
        self.n = n
        self.triples = [sum(1 << i for i in c) for c in combinations(range(n), 3)]
        clusters = [[1]]  # a tree is the list of its clusters (sets of leaves below a vertex)
        for leaf in range(1, n):
            new, bit = [], 1 << leaf
            for tree in clusters:
                for edge in tree:  # hang the new leaf on the edge above the cluster "edge"
                    new.append([c | bit if c & edge == edge and c != edge else c for c in tree] + [edge | bit, bit])
            clusters = new
        self.codes = [self.code(tree) for tree in clusters]
        self.inside = {}
        for x in range(1 << n):
            self.inside[x] = sum(1 << 2 * i for i, t in enumerate(self.triples) if t & x == t)
        self.memo = {}

    def code(self, tree):
        out = 0
        for i, t in enumerate(self.triples):
            for c in tree:
                pair = c & t
                if pair != t and pair & (pair - 1):  # exactly two of the three taxa are below this vertex
                    odd = t ^ pair
                    low = t & -t
                    high = 1 << t.bit_length() - 1
                    out |= (1 if odd == high else 2 if odd == low else 3) << 2 * i
                    break
        return out

    def groups(self, family):
        """For every topology assignment on the family: the set of all sets of three taxa that it resolves."""
        e = 0
        for x in family:
            e |= self.inside[x]
        if e not in self.memo:
            mask, full, ones = 3 * e, self.inside[(1 << self.n) - 1], {}
            for c in self.codes:
                key = c & mask
                if key in ones:
                    first, alive = ones[key]
                    d = c ^ first
                    ones[key] = (first, alive & ~((d | d >> 1) & full))
                else:
                    ones[key] = (c, full)
            self.memo[e] = sorted({alive for first, alive in ones.values()})
        return self.memo[e]

    def resolvable(self, family):
        out = 0
        for g in self.groups(family):
            out |= g
        return out

    def cross_triples(self, family):
        """The set of cross triples for every partition of the family into at least two blocks."""
        total = 0
        for x in family:
            total |= x
        out = []

        def go(i, blocks):
            if i == len(family):
                if len(blocks) > 1:
                    cross = self.inside[total]
                    for b in blocks:
                        cross &= ~self.inside[b]
                    out.append(cross)
                return
            for j in range(len(blocks)):
                go(i + 1, blocks[:j] + [blocks[j] | family[i]] + blocks[j + 1:])
            go(i + 1, blocks + [family[i]])

        go(0, [])
        return out

    def is_grove(self, family):
        r = self.resolvable(family)
        return all(c == 0 or c & r for c in self.cross_triples(family))

    def is_strict(self, family):
        r = self.resolvable(family)
        return all(c & r for c in self.cross_triples(family))


def union_of(family):
    out = 0
    for x in family:
        out |= x
    return out


def own_taxa(family):
    """Condition (i) of Theorem 1.4."""
    return all(x & ~union_of(family[:i] + family[i + 1:]) for i, x in enumerate(family))


def size(x):
    return bin(x).count("1")


def thin(q):
    return all(size(union_of(s)) >= k + 2 for k in range(1, len(q) + 1) for s in combinations(q, k))


def spanned(family, triples):
    """Condition (ii) of Theorem 1.4: a tight set of triples with all taxa, by trying all sets."""
    total = union_of(family)
    e = [t for t in triples if any(t & x == t for x in family)]
    d = size(total)
    return d >= 3 and any(union_of(q) == total and thin(q) for q in combinations(e, d - 2))


def families_with_own_taxa(n):
    """All families with at least two members in which every member has a taxon of its own. If a member X has none, then
    the partition into X and the rest has no cross triple, so other families cannot be strictly informative."""
    out = []

    def go(first, family):
        if len(family) > 1:
            out.append(tuple(family))
        for x in range(first, 1 << n):
            if own_taxa(family + [x]):
                go(x + 1, family + [x])

    go(1, [])
    return out


def main():
    rnd = random.Random(2013)
    all_trees = {n: Trees(n) for n in (4, 5, 6, 7)}
    print("trees with 4, 5, 6, 7 leaves:", [len(all_trees[n].codes) for n in (4, 5, 6, 7)])
    if [len(all_trees[n].codes) for n in (4, 5, 6, 7)] != [15, 105, 945, 10395]:
        fail("wrong number of trees")

    # examples of the source and of Section 6
    t5, t6, t7 = all_trees[5], all_trees[6], all_trees[7]
    b = bits
    for family, strict, grove, t in (
            ((b(1, 2, 3), b(2, 3, 4)), True, True, t5),
            ((b(1, 2, 3), b(1)), False, True, t5),
            ((b(1, 4, 5), b(1)), False, True, t5),
            ((b(1, 2, 3), b(1), b(1, 4, 5)), False, False, t5),
            ((b(1, 2, 3), b(2, 3, 4), b(1, 3, 4)), False, True, t5),
            ((b(1, 2, 3), b(1, 4, 5), b(2, 4, 6), b(3, 5, 6)), False, True, t6),
            ((b(4, 5, 6), b(5, 6, 7)), True, True, t7),
            ((b(1, 2, 3), b(2, 3, 4), b(4, 5, 6), b(5, 6, 7)), False, False, t7),
            ((b(2, 3, 6), b(1, 4, 5), b(2, 4, 5, 7)), False, False, t7),
            ((b(1, 2, 5), b(1, 3, 4, 6), b(2, 3, 4, 7)), True, True, t7)):
        if (t.is_strict(family), t.is_grove(family)) != (strict, grove):
            fail("example " + show(family))
        print("  %-28s strictly informative: %-5s  grove: %s" % (show(family), strict, grove))
    k4 = (b(1, 2, 3), b(1, 4, 5), b(2, 4, 6), b(3, 5, 6))
    if size(t6.resolvable(k4)) != 20:
        fail("not all 20 sets are resolvable for " + show(k4))
    f = (b(1, 2, 5), b(1, 3, 4, 6), b(2, 3, 4, 7))
    if [size(x & y) for x, y in combinations(f, 2)] != [1, 1, 2]:
        fail("overlaps of " + show(f))

    for n in (4, 5, 6):
        t = all_trees[n]
        families = families_with_own_taxa(n)
        strict = []
        for f in families:  # Theorem 1.4, every member has a taxon of its own here
            s = t.is_strict(f)
            if s != spanned(f, t.triples):
                fail("Theorem 1.4 for " + show(f))
            if s:
                strict.append(f)
                crosses = t.cross_triples(f)
                if not any(all(c & g for c in crosses) for g in t.groups(f)):
                    fail("no topology assignment serves all partitions of " + show(f))
        for _ in range(1500):  # families in which some member has no taxon of its own
            f = tuple(sorted(rnd.sample(range(1, 1 << n), rnd.randint(2, 5))))
            if t.is_strict(f) != (own_taxa(f) and spanned(f, t.triples)):
                fail("Theorem 1.4 for " + show(f))
        # unions. For n = 6 one of the common members is 123, 1234 or 12345 after a renaming of the taxa.
        pairs, unions = 0, set()
        if n < 6:
            for f, g in combinations(strict, 2):
                if set(f) & set(g) or size(union_of(f) & union_of(g)) >= COMMON_TAXA:
                    pairs += 1
                    unions.add(tuple(sorted(set(f) | set(g))))
        else:
            for x in (b(1, 2, 3), b(1, 2, 3, 4), b(1, 2, 3, 4, 5)):
                some = [f for f in strict if x in f]
                for f, g in combinations(some, 2):
                    pairs += 1
                    unions.add(tuple(sorted(set(f) | set(g))))
            for _ in range(3000):
                f, g = rnd.sample(strict, 2)
                if size(union_of(f) & union_of(g)) >= COMMON_TAXA:
                    pairs += 1
                    unions.add(tuple(sorted(set(f) | set(g))))
        for i, u in enumerate(sorted(unions)):
            whole = t.inside[union_of(u)]
            if t.resolvable(u) & whole != whole:
                fail("Theorem 1.2: not everything is resolvable for " + show(u))
            if (n < 6 or i % 40 == 0) and not t.is_grove(u):
                fail("the union is no grove: " + show(u))
        print("%d taxa: %d families, %d strictly informative groves, %d pairs, %d different unions, all groves"
              % (n, len(families), len(strict), pairs, len(unions)))

    # 7 taxa: the grove {123, 234} and every grove {abc, bcd}. One common taxon is not enough, two are.
    first, count = (b(1, 2, 3), b(2, 3, 4)), {}
    for bc in combinations(range(1, 8), 2):
        for a, d in combinations([i for i in range(1, 8) if i not in bc], 2):
            second = (b(a, *bc), b(d, *bc))
            k = size(union_of(first) & union_of(second))
            u = tuple(sorted(set(first + second)))
            whole = t7.inside[union_of(u)]
            good = t7.resolvable(u) & whole == whole
            if good != (k >= COMMON_TAXA) or t7.is_grove(u) != good:
                fail("%d common taxa: %s and %s" % (k, show(first), show(second)))
            count[k] = count.get(k, 0) + 1
    print("7 taxa: {123, 234} with all groves {abc, bcd}, by the number of common taxa:", sorted(count.items()))
    print("time: %.1f seconds" % (time.time() - START))
    print("CONFIRMED")


main()
