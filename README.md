# abLEMON: a better LEMON, and an able one

[![CI](https://github.com/dmeoli/abLEMON/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/dmeoli/abLEMON/actions/workflows/ci.yml)
[![Packaging](https://github.com/dmeoli/abLEMON/actions/workflows/packaging.yml/badge.svg?branch=master)](https://github.com/dmeoli/abLEMON/actions/workflows/packaging.yml)
[![Release](https://img.shields.io/github/v/release/dmeoli/abLEMON)](https://github.com/dmeoli/abLEMON/releases)
[![Documentation](https://img.shields.io/badge/docs-online-blue)](https://dmeoli.github.io/abLEMON/)
[![Manual](https://img.shields.io/badge/docs-Manual-blue)](https://dmeoli.github.io/abLEMON/manual/)
[![Sphinx](https://img.shields.io/badge/docs-Sphinx-blue)](https://dmeoli.github.io/abLEMON/sphinx/)
[![C++ Standard](https://img.shields.io/badge/C%2B%2B-11%20to%2023-blue)](https://en.cppreference.com/w/cpp)
[![Platforms](https://img.shields.io/badge/platforms-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)](https://github.com/dmeoli/abLEMON/actions/workflows/ci.yml)
[![Homebrew](https://img.shields.io/badge/homebrew-dmeoli%2Fablemon-orange)](https://github.com/dmeoli/homebrew-ablemon)
[![License: BSL-1.0](https://img.shields.io/badge/License-BSL_1.0-blue.svg)](https://www.boost.org/LICENSE_1_0.txt)

abLEMON (formerly lemon-ng) is a maintained fork of
[LEMON](https://lemon.cs.elte.hu/trac/lemon), the Library for Efficient
Modeling and Optimization in Networks, i.e., a C++ template library of graphs,
maps and heaps and of the algorithms of network optimization built on them
(shortest paths, maximum and minimum cost flows, matchings, connectivity, cuts
and cycles), written by the Egerváry Research Group of the Eötvös Loránd
University of Budapest. LEMON has had no release since 1.3.1 (2014); hence, the
fixes collected in the meantime by its trac and by its forks were never
distributed, and its headers no longer compile with the compilers and the
standards of today (e.g., C++20 removed the members of `std::allocator` that
`ArrayMap` and `ListPath` call). Its documentation is at
<https://dmeoli.github.io/abLEMON/>. abLEMON starts from the last revision of
the Mercurial repository of LEMON, whose history it keeps. Its headers are
still `lemon/` and its namespace is still `lemon`; hence, a program written for
LEMON may be compiled with abLEMON unchanged (and, possibly, with fewer
warnings).

## Differences from LEMON 1.3.1

**Portability.** With GCC, Clang, AppleClang and MSVC, the library
compiles without warnings from C++11 to C++23. In particular, the allocators go
through `std::allocator_traits`, the iterators no longer derive from the
deprecated `std::iterator`, and the dynamic exception specifications are
`noexcept`. Also, the headers survive the macros `min` and `max` of
`<windows.h>` and `MIN` and `MAX` of `<sys/param.h>`, and each of them
is self-contained.

**Correctness.** Several defects of the algorithms and of the data structures
are fixed, most of them with a test that failed before the fix. For instance,
`RadixHeap` mixed the items of adjacent boxes (the old code was wrong on 18892
of 20000 random sequences of operations), and `BinomialHeap` truncated
fractional priorities and could loop in `pop()`. Furthermore, `Vf2` and `Vf2pp`
indexed a map with `INVALID`, `CbcMip` reported a proven infeasible problem as
feasible, and `BellmanFord` could delete a map of the user;
`GrossoLocatelliPullanMc` ran for ever on a graph with a loop, and
`Circulation` read past its storage on an empty digraph. `SoplexLp` did not
compile with SoPlex 5 and later and gave the Farkas proof of the dual as its
primal ray, `GlpkMip` and `CbcMip` misread an integer column with fractional
bounds, `CapacityScaling` did not compile on types narrower than `int`, and the
price refinement of `CostScaling` could write past the end of its buckets.
Default-constructed, the items of the graphs are now `INVALID`, and the fields
that some classes copied while still uninitialized are now initialized.

**Minimum cost flow.** The four algorithms solve problems with floating-point
costs, capacities and supplies, on which `NetworkSimplex` typically pivoted for
ever or reported infeasibility, since it compared reduced costs and residual
flows against an exact zero, and the other three asked for integer data; the
tolerances are relative to the data unless `tolerances()` sets them.
`NetworkSimplex` also updates the potentials on the smaller side of the tree at
each pivot, `CostScaling` and `CycleCanceling` find their starting flow on
their residual network, and `CapacityScaling` uses a 4-ary heap. Also, the four
answer that a digraph without nodes has an optimal (empty) flow, and certify an
answer that is not optimal: `infeasibleCut()` gives a set of nodes whose supply
exceeds what the arcs out of it can carry, and `unboundedCycle()` a directed
cycle of negative cost and infinite capacity. Furthermore, `infeasibleCuts()`
gives the k most violated such sets in order (Lawler's partition, with one
maximum flow per part), `disjointInfeasibleCuts()` violated sets with no node
and no arc in common, and `unboundedCycles()` arc-disjoint cycles in the order
of their mean costs, since the cycle of least total cost is NP-hard to find. A
battery runs every algorithm, with each of its methods, on limit cases and on
random instances, with integer and floating-point data, and checks each answer
by its certificate and against the others. `KBestExtremeFlows` gives the K
vertices of least cost of the polyhedron of the flows in order (the optimal
ones first, then those within a gap of the optimum), by Murty's ranking of the
extreme points, i.e., the pivots of the network simplex from the bases of the
vertices already given (with a limit on the bases it expands, in all and for
each vertex, beyond which the vertices are still given in order but may not be
the K best ones, as at a degenerate vertex, e.g., a path of a shortest path
problem, whose bases are as many as the trees containing it), or, enumerating
no basis, by the cycles of least reduced cost (the other optimal vertices
through the cycles of zero reduced cost, then the best vertices one such cycle
away from an optimal one), and distinct optimal potentials, the trees of the
shortest paths of the reduced costs from and to each node, and `KBestFlows` the
K integer flows of least cost, by the algorithm of Hamacher; both start from an
optimal flow that any of the four may find.

**New algorithms and structures.** `HopcroftKarp` finds a maximum matching of a
bipartite graph, with the vertex cover that proves it, and `MinCostAssignment`
a minimum cost matching that covers the red nodes, with its dual potentials.
`BidirDijkstra` and `AStar` find a shortest path between two nodes, by two
searches that meet halfway and by a search guided by an admissible heuristic.
`TomitaSekiMc` finds a maximum clique and proves it maximum, next to the
heuristic `GrossoLocatelliPullanMc`, and `StaticGraph` is the undirected
counterpart of `StaticDigraph`. `Preflow::init()` may start from the maximum
flow of another `Preflow`, e.g., after a change of the capacities. With
`-DLEMON_BUILD_MODULE=ON`, on Clang 16 or MSVC 19.34, the library is also the
C++20 module `lemon`.

**Building and installing.** The build with CMake (3.19 or later) honors
`CMAKE_CXX_STANDARD`, takes the version from the tag of git, and can leave out
the tests, the demos, the tools and the documentation; what it installs (a
CMake configuration with the target `LEMON::lemon`, and `lemon.pc`) may be
moved to another prefix and follows `GNUInstallDirs`; another project may also
take LEMON in by `add_subdirectory()` or `FetchContent`. On Windows LEMON may
be a DLL. The LP and MIP backends (GLPK, CPLEX, CLP and CBC, SoPlex) are found
through their own CMake configurations where they have one, and named in the
installed configuration by their file names. Makefiles build the library, the
tests, the tools and the demos with GNU make and no configuration step. Each
change is built and tested by the continuous integration on Linux, macOS and
Windows, with the compilers above, under the address and undefined behavior
sanitizers, with the makefiles and from an installation. The packages of
conda-forge and vcpkg (in review), of Conan and the Homebrew tap
`dmeoli/ablemon` are built from the recipes of `packaging/` at every release.

The fixes contributed to LEMON by Peter Madarasi (`BinomialHeap`, `Vf2`),
Jörg Winkler (self-contained headers), Bernhard X. Kausler (the iterable
maps), Martin Heistermann (`WinLock`), rturrado (the LGF readers under C++23)
and Fredrik Bräutigam (CMake) are in the history with their authors, whose log
lists all the changes.

## User manual

A user manual, which describes every class of the library family by family
(the problem each algorithm solves, its theory with the proofs, its
complexity as implemented and its pseudocode), with programs that are
compiled and run as tests, lives in [`manual/`](manual/), in two forms built
from the same Markdown sources:

- **PDF**: [abLEMON - A User Manual](manual/abLEMON-manual.pdf), also
  attached to each release;
- **Web**: <https://dmeoli.github.io/abLEMON/manual/>.

## Building and installing

With CMake, as for LEMON (see [INSTALL](INSTALL) for the options):

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build
cmake --install build --prefix /usr/local
```

With GNU make, without a configuration step:

```sh
make -f makefile-lib            # lib/libemon.a
make -C test check              # the tests, built and run
```

A CMake project finds the installed library with

```cmake
find_package(LEMON CONFIG REQUIRED)
target_link_libraries(main PRIVATE LEMON::lemon)
```

while other build systems can use `pkg-config --cflags --libs lemon`. Built
with `-DLEMON_BUILD_MODULE=ON` (CMake 3.28, Ninja, and Clang 16 or MSVC
19.34), it also installs the C++20 module `lemon`: a unit linked to
`LEMON::lemon_module` can write `import lemon;` in place of the headers. A
project built with make can instead include `makefile-c`, which defines the
objects, the `-I` directives and the headers of the library (see
[INSTALL](INSTALL)).

## Source tree

`lemon/` holds the library and `test/` the programs that check it. `tools/`
has a generator of random graphs, a converter from the DIMACS formats and a
solver of DIMACS instances, and `demo/` has a few programs to start from.
In `doc/` is the documentation, which Doxygen builds with the target `html`
of CMake, in `sphinx/` the site of the same reference built by Sphinx from the
XML of Doxygen (<https://dmeoli.github.io/abLEMON/sphinx/>), in `manual/` the
user manual, and `scripts/` has the tools of the development.

## Code style

Its code follows the style of the repository
[code-style](https://github.com/dmeoli/code-style), i.e., its `.clang-format`
with what its `format.py` adds to it (e.g., `return( x );` and a space before
each comma), which clang-format has no option for. On a pull request, the
continuous integration checks the lines that the request changes, and posts
the changes that put them in the style as suggestions on them; with that
repository cloned in `~/code-style`,

```sh
~/code-style/code-format --since origin/master FILE...
```

does the same before a commit. This needs clang-format 22 (e.g., `pip install
clang-format==22.1.5`); `~/code-style/ide-format` does it on the file that an
IDE shows, and `~/code-style/hooks/install-hooks .` installs a hook of git
that stops a commit out of the style.

## Citing

A work that uses abLEMON may cite it by the metadata of
[`CITATION.cff`](CITATION.cff) (on GitHub, "Cite this repository" gives them as
BibTeX and APA), i.e.,

```bibtex
@software{abLEMON,
  author  = {Dezs{\H{o}}, Bal{\'a}zs and J{\"u}ttner, Alp{\'a}r and
             Kov{\'a}cs, P{\'e}ter and Lad{\'a}nyi, {\'A}kos and Meoli, Donato},
  title   = {{abLEMON}: a better {LEMON}, and an able one},
  url     = {https://github.com/dmeoli/abLEMON},
  license = {BSL-1.0},
  version = {1.10.0},
  year    = {2026}
}
```

and, for the design of the library, the paper of LEMON:

```bibtex
@article{LEMON,
  author  = {Dezs{\H{o}}, Bal{\'a}zs and J{\"u}ttner, Alp{\'a}r and
             Kov{\'a}cs, P{\'e}ter},
  title   = {{LEMON} -- an Open Source {C++} Graph Template Library},
  journal = {Electronic Notes in Theoretical Computer Science},
  volume  = {264},
  number  = {5},
  pages   = {23--45},
  year    = {2011},
  doi     = {10.1016/j.entcs.2011.06.003}
}
```

## License

abLEMON is distributed, as LEMON, under the Boost Software License 1.0
(see [LICENSE](LICENSE)).
