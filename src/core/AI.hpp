#ifndef AI_HPP
#define AI_HPP

#include "Board.hpp"
#include "AIInterface.hpp"
#include <algorithm>
#include <chrono>
#include <list>
#include <vector>

struct AISearchResult {
    int row;
    int col;
    int score;
    int nodesEvaluated;
    double searchTimeMs;
    int depthUsed;
};

std::list<std::tuple<int, int>> generateLegalMoves(const Board& board);
int heuristicEvaluation(const Board& board, Player player = Player::NONE);
std::list<std::tuple<int, int>> CandidateOrdering(const Board& board);
AISearchResult searchBestMove(const Board& board, int targetDepth = 4);
std::tuple<int, int> chooseBestMove(const Board& board);

#endif // AI_HPP
