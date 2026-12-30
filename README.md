# The union of two intersecting strictly informative groves is a grove

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

Biologists often have data for some groups of species only, and every group gives its own evolutionary tree. When can trees for
different groups, taken together, tell something new? C. Ané, O. Eulenstein, R. Piaggio-Talice and M. J. Sanderson studied this
question in 2009 with a notion that they called a grove [1]. M. Fischer made a conjecture about it [2]. The paper in this repository,
[paper.tex](paper.tex), proves the conjecture.

The paper is on Hexagon: [hexagon:2612.11871](https://hexagonmath.org/2612.11871).

## An example

One tree has the species 1, 2, 3 and says that 1 and 2 are closest. Another one has 2, 3, 4 and says that 2 and 3 are closest. There is
only one way to fit them together:

          /\
         /\ \
        /\ \ \
       1  2 3 4

So the two trees together say, for example, that 1 and 2 are closer to each other than to 4. None of the two groups contains 1, 2 and 4.

If the groups are 1, 2, 3 and 3, 4, 5, nothing like this can happen. Species 3 alone does not tie the trees together, and every tree for
3, 4, 5 can be hung on the first one in many ways.

## The question

Take a set of groups of species and divide it into parts in any way. Three species that are in no part together are called a cross triple.
The set is a strictly informative grove if, for every way of dividing it, there are trees for the groups that settle at least one cross
triple. It is a grove if this is true whenever there are cross triples at all.

Fischer showed that two groves with a common group can have a union that is not a grove. They conjectured that this cannot happen if both
groves are strictly informative.

## The answer

The conjecture is true. It is even enough that the two groves have two species in common, and then every three species in the union can be
settled by suitable trees for the groups. One common species is not enough: 123, 234 and 456, 567 (where 123 is the group of the species
1, 2, 3) are two strictly informative groves, and their union is not a grove.

The reason is a rule that only needs counting. Three species can be settled if and only if they lie in a set D of species for which one can
choose |D| - 2 triples such that

- each triple is contained in D and in one of the groups, and
- any k of the triples contain together at least k + 2 species.

For the groups 125, 1346 and 2347 one can take D = 1234567 and the five triples 125, 134, 146, 234, 247. So here every three species can be
settled.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about ten seconds. The last line has to be CONFIRMED. The program knows
only the definitions. It lists all trees with up to 7 species, finds out what every choice of trees for the groups settles, and goes through
all ways of dividing the groups. For up to 6 species it checks all pairs of strictly informative groves with a common group (for 6 species up
to a renaming of the species).

    python3 second_check.py

This takes about 15 seconds. It shares no code with the first program. It compares the counting rule with the algorithm of Aho, Sagiv,
Szymanski and Ullman [3] on random examples, and it carries out the construction in the proof.

The programs only cover small cases. That the statement holds for every number of species rests on the proof, which does not use them.

## Earlier work

- Ané, Eulenstein, Piaggio-Talice and Sanderson [1] introduced groves and conjectured that two groves with a common group always have a grove
  as their union. Fischer [2] found that this is false, defined strictly informative groves, and conjectured the statement that is proved here.
- Sets of triples with the counting property (any k of them contain together at least k + 2 species) were studied by Dress and Steel [4] and by
  Huber, Moulton and Steel [5], who call them thin. That any trees for the triples of a thin set fit together is due to them and to Grünewald [6].
- The proof uses the algorithm of Aho and others [3], results of Bryant and Steel [7], and a theorem of Lovász on hypergraphs [8].

How the work was made is stated in the Acknowledgments of the paper.

1. C. Ané, O. Eulenstein, R. Piaggio-Talice and M. J. Sanderson, [Groves of phylogenetic trees](https://doi.org/10.1007/s00026-009-0017-x),
   *Annals of Combinatorics* 13 (2009), 139-167.
2. M. Fischer, [Mathematical aspects of phylogenetic groves](https://arxiv.org/abs/1104.2562), *Annals of Combinatorics* 17 (2013), 295-310.
3. A. V. Aho, Y. Sagiv, T. G. Szymanski and J. D. Ullman, [Inferring a tree from lowest common ancestors with an application to the optimization
   of relational expressions](https://doi.org/10.1137/0210030), *SIAM Journal on Computing* 10 (1981), 405-421.
4. A. Dress and M. Steel, [A Hall-type theorem for triplet set systems based on medians in trees](https://arxiv.org/abs/0906.4271), *Applied
   Mathematics Letters* 22 (2009), 1789-1792.
5. K. T. Huber, V. Moulton and M. Steel, [Phylogenetic flexibility via Hall-type inequalities and
   submodularity](https://arxiv.org/abs/1710.08946), *Bulletin of Mathematical Biology* 81 (2019), 598-617.
6. S. Grünewald, [Slim sets of binary trees](https://arxiv.org/abs/1006.5280), *Journal of Combinatorial Theory, Series A* 119 (2012), 323-330.
7. D. Bryant and M. Steel, [Extension operations on sets of leaf-labelled trees](https://doi.org/10.1006/aama.1995.1020), *Advances in Applied
   Mathematics* 16 (1995), 425-453.
8. L. Lovász, [A generalization of König's theorem](https://doi.org/10.1007/BF01894789), *Acta Mathematica Academiae Scientiarum Hungaricae* 21
   (1970), 443-446.

## Files

- [paper.tex](paper.tex): the paper with the complete proof
- [verify.py](verify.py) and [second_check.py](second_check.py): the two programs


## License and citation

Programs: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and [LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use
[CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.
