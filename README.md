# AI Course Exercises

Two Python exercises from an artificial intelligence course. The repository name is historical. Neither file solves sudoku.

## genetic_search.py

A small genetic algorithm framework. It takes a candidate factory, a fitness function, a crossover function and a mutation function, then runs selection, reproduction and mutation for a set number of generations. It validates its arguments and supports maximising or minimising the score.

There is no concrete problem wired in. To use it you supply your own candidate, fitness, crossover and mutation functions.

## Depth_First_Search.py

Depth-first search over a fixed five-node graph. It prints a path from the start node to the goal.

```
python Depth_First_Search.py
```

The genetic algorithm file defines functions only, so it does nothing when run on its own.

## Author

Mohamed Basem
