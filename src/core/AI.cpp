#include "AI.hpp"
#include "Heuristic.hpp"

#include <algorithm>
#include <chrono>
#include <tuple>
#include <vector>
#include <limits>

// ─────────────────────────────────────────────────────────────────────────────
//  Fast leaf evaluator — O(361 × 4 dirs), zero board copies
// ─────────────────────────────────────────────────────────────────────────────
static int fastEval(const Board& board, Player player) {
    const int dirs[4][2] = {{0,1},{1,0},{1,1},{1,-1}};

    // inline lambda: score a line of `p` starting at (r,c) going (dr,dc)
    auto lineScore = [&](int r, int c, int dr, int dc, Player p) -> int {
        // Only score from the line start to avoid double-counting
        int pr = r - dr, pc = c - dc;
        if (pr >= 0 && pr < Board::SIZE && pc >= 0 && pc < Board::SIZE &&
            board.getCell(pr, pc) == p) return 0;

        int count = 0, rr = r, cc = c;
        while (rr >= 0 && rr < Board::SIZE && cc >= 0 && cc < Board::SIZE &&
               board.getCell(rr, cc) == p) {
            count++; rr += dr; cc += dc;
        }
        if (count == 0) return 0;

        int openEnds = 0;
        if (rr >= 0 && rr < Board::SIZE && cc >= 0 && cc < Board::SIZE &&
            board.getCell(rr, cc) == Player::NONE) ++openEnds;
        int br = r - dr, bc = c - dc;
        if (br >= 0 && br < Board::SIZE && bc >= 0 && bc < Board::SIZE &&
            board.getCell(br, bc) == Player::NONE) ++openEnds;

        if (count >= 5) return 1000000;
        if (count == 4 && openEnds == 2) return 100000;
        if (count == 4 && openEnds == 1) return  10000;
        if (count == 3 && openEnds == 2) return   5000;
        if (count == 3 && openEnds == 1) return    500;
        if (count == 2 && openEnds == 2) return    100;
        if (count == 2 && openEnds == 1) return     10;
        return 1;
    };

    int myScore  = 0;
    int oppScore = 0;

    // Capture score
    int pCap = (player == Player::BLACK) ? board.blackStonesCaptured : board.whiteStonesCaptured;
    int oCap = (player == Player::BLACK) ? board.whiteStonesCaptured : board.blackStonesCaptured;
    myScore  += pCap * 30000;
    oppScore += oCap * 30000;

    // Line pattern scores
    for (int r = 0; r < Board::SIZE; ++r) {
        for (int c = 0; c < Board::SIZE; ++c) {
            Player cell = board.getCell(r, c);
            if (cell == Player::NONE) continue;
            for (const auto& d : dirs) {
                int s = lineScore(r, c, d[0], d[1], cell);
                if (cell == player) myScore  += s;
                else                oppScore += s;
            }
        }
    }
    return myScore - oppScore;
}

// ─────────────────────────────────────────────────────────────────────────────
//  Negamax with Alpha-Beta + time-limit guard
// ─────────────────────────────────────────────────────────────────────────────
using Clock = std::chrono::high_resolution_clock;
using TimePoint = std::chrono::time_point<Clock>;

static bool timesUp(const TimePoint& start, double limitMs) {
    auto elapsed = std::chrono::duration<double, std::milli>(Clock::now() - start).count();
    return elapsed >= limitMs;
}

static const int INF = 1'000'000'000;

// Returns -INF as a sentinel when time runs out mid-search
static int negamax(Board& board, int depth, int alpha, int beta,
                   Player player, int& nodes,
                   const TimePoint& start, double limitMs) {
    nodes++;

    // Check time BEFORE any expensive operation
    if (timesUp(start, limitMs)) return -INF; // sentinel: abort

    if (board.isGameOver()) {
        if (board.getWinner() == player)       return  10'000'000 + depth;
        if (board.getWinner() != Player::NONE) return -10'000'000 - depth;
        return 0;
    }
    if (depth <= 0) return fastEval(board, player);

    // getRankedMoves is the most expensive call per node — guard it too
    if (timesUp(start, limitMs)) return -INF;
    std::vector<ScoredMove> candidates = getRankedMoves(board, player);
    if (candidates.empty()) return fastEval(board, player);

    // Tighter branching: keeps search tree bounded under time pressure
    // depth>=4 -> 8 branches, depth>=2 -> 7 branches, depth 1 -> 6 branches
    size_t maxBranch = (depth >= 4) ? 8 : (depth >= 2 ? 7 : 6);
    if (candidates.size() > maxBranch) candidates.resize(maxBranch);

    Player opp = (player == Player::BLACK) ? Player::WHITE : Player::BLACK;

    for (const auto& mv : candidates) {
        // Check time before each child to avoid runaway iterations
        if (timesUp(start, limitMs)) return -INF;
        if (!board.isValidMove(mv.row, mv.col)) continue;
        Board next(board);
        next.currentPlayer = player;
        if (!next.makeMove(mv.row, mv.col)) continue;

        int score = -negamax(next, depth - 1, -beta, -alpha, opp, nodes, start, limitMs);

        if (score == -INF) return -INF; // propagate abort

        if (score > alpha) alpha = score;
        if (alpha >= beta) break; // Alpha-Beta cutoff
    }
    return alpha;
}

// ─────────────────────────────────────────────────────────────────────────────
//  Public implementations
// ─────────────────────────────────────────────────────────────────────────────

std::list<std::tuple<int, int>> generateLegalMoves(const Board& board) {
    std::list<std::tuple<int, int>> moves;
    for (int r = 0; r < Board::SIZE; ++r) {
        for (int c = 0; c < Board::SIZE; ++c) {
            if (!board.isValidMove(r, c)) continue;
            bool near = false;
            for (int dr = -1; dr <= 1 && !near; ++dr)
                for (int dc = -1; dc <= 1 && !near; ++dc) {
                    if (!dr && !dc) continue;
                    int nr = r+dr, nc = c+dc;
                    if (nr>=0&&nr<Board::SIZE&&nc>=0&&nc<Board::SIZE&&
                        board.getCell(nr,nc)!=Player::NONE) near = true;
                }
            if (near) moves.push_back({r, c});
        }
    }
    if (moves.empty()) moves.push_back({Board::SIZE/2, Board::SIZE/2});
    return moves;
}

int heuristicEvaluation(const Board& board, Player player) {
    if (player == Player::NONE) player = board.getCurrentPlayer();
    return fastEval(board, player);
}

std::list<std::tuple<int, int>> CandidateOrdering(const Board& board) {
    std::list<std::tuple<int, int>> result;
    for (const auto& m : getRankedMoves(board, board.getCurrentPlayer()))
        result.push_back({m.row, m.col});
    return result;
}

// ─────────────────────────────────────────────────────────────────────────────
//  searchBestMove — Iterative Deepening with a 450ms time budget
//  Starts at depth 1 and deepens until time runs out.
//  Subject requirement: < 500ms total.
//  getRankedMoves is now O(candidates × 4 dirs) with zero board copies, so
//  it completes in <10ms on any board state, leaving ~450ms for tree search.
// ─────────────────────────────────────────────────────────────────────────────
AISearchResult searchBestMove(const Board& board, int /*targetDepth*/) {
    auto start = Clock::now();
    constexpr double TIME_LIMIT_MS = 450.0;  // Budget — getRankedMoves is now sub-10ms

    Player player = board.getCurrentPlayer();
    std::vector<ScoredMove> candidates = getRankedMoves(board, player);

    AISearchResult result;
    result.row = Board::SIZE / 2;
    result.col = Board::SIZE / 2;
    result.score = 0;
    result.nodesEvaluated = 0;
    result.searchTimeMs = 0.0;
    result.depthUsed = 0;

    if (candidates.empty()) {
        result.searchTimeMs = std::chrono::duration<double,std::milli>(Clock::now()-start).count();
        return result;
    }

    // Immediate win / must-block: no need to search deeper
    if (candidates.front().score >= 900000) {
        result.row   = candidates.front().row;
        result.col   = candidates.front().col;
        result.score = candidates.front().score;
        result.nodesEvaluated = 1;
        result.depthUsed = 1;
        result.searchTimeMs = std::chrono::duration<double,std::milli>(Clock::now()-start).count();
        return result;
    }

    // Limit root branches to preserve quality while bounding first-iteration cost
    if (candidates.size() > 15) candidates.resize(15);

    Player opp = (player == Player::BLACK) ? Player::WHITE : Player::BLACK;

    // Use best result from last completed depth as fallback
    int bestRow = candidates.front().row;
    int bestCol = candidates.front().col;
    int bestScore = candidates.front().score;
    int totalNodes = 0;
    int reachedDepth = 0;

    // Iterative deepening: depth 1 → 2 → 3 → ... until time runs out
    for (int depth = 1; depth <= 20; ++depth) {
        if (timesUp(start, TIME_LIMIT_MS)) break;

        int iterBestScore = -INF;
        int iterBestRow = bestRow;
        int iterBestCol = bestCol;
        bool aborted = false;
        int iterNodes = 0;

        for (const auto& mv : candidates) {
            if (timesUp(start, TIME_LIMIT_MS)) { aborted = true; break; }
            if (!board.isValidMove(mv.row, mv.col)) continue;

            Board next(board);
            next.currentPlayer = player;
            if (!next.makeMove(mv.row, mv.col)) continue;

            int score = -negamax(next, depth - 1, -INF, INF, opp, iterNodes, start, TIME_LIMIT_MS);

            if (score == -INF) { aborted = true; break; } // time ran out mid-search

            if (score > iterBestScore) {
                iterBestScore = score;
                iterBestRow = mv.row;
                iterBestCol = mv.col;
            }
        }

        totalNodes += iterNodes;

        if (!aborted) {
            // Full depth completed — commit these results
            bestRow   = iterBestRow;
            bestCol   = iterBestCol;
            bestScore = iterBestScore;
            reachedDepth = depth;
        }
        // else: partial iteration — keep previous depth's best move

        if (iterBestScore >= 9'000'000) break; // Found forced win, stop
    }

    result.row = bestRow;
    result.col = bestCol;
    result.score = bestScore;
    result.nodesEvaluated = std::max(1, totalNodes);
    result.depthUsed = reachedDepth;
    result.searchTimeMs = std::chrono::duration<double,std::milli>(Clock::now()-start).count();
    return result;
}

std::tuple<int, int> chooseBestMove(const Board& board) {
    auto res = searchBestMove(board, 0);
    return {res.row, res.col};
}
