#include "Heuristic.hpp"
#include <algorithm>
#include <cstdlib>
#include <iostream>

namespace {
    bool g_evaluatorDebugEnabled = false;

    inline bool inBounds(int r, int c) {
        return r >= 0 && r < Board::SIZE && c >= 0 && c < Board::SIZE;
    }

    const char* playerName(Player player) {
        if (player == Player::BLACK) return "BLACK";
        if (player == Player::WHITE) return "WHITE";
        return "NONE";
    }

    Player opponentOf(Player player) {
        return (player == Player::BLACK) ? Player::WHITE : Player::BLACK;
    }

    bool isDirectionStart(const Board& board, int row, int col, int dRow, int dCol, Player player) {
        if (board.getCell(row, col) == Player::NONE) return true;
        return board.getCell(row - dRow, col - dCol) != player;
    }

    bool hasNearbyStone(const Board& board, int row, int col, int radius) {
        for (int dr = -radius; dr <= radius; ++dr) {
            for (int dc = -radius; dc <= radius; ++dc) {
                if (dr == 0 && dc == 0) continue;
                int r = row + dr, c = col + dc;
                if (!inBounds(r, c)) continue;
                if (board.getCell(r, c) != Player::NONE) return true;
            }
        }
        return false;
    }

    bool boardHasAnyStone(const Board& board) {
        for (int row = 0; row < Board::SIZE; ++row)
            for (int col = 0; col < Board::SIZE; ++col)
                if (board.getCell(row, col) != Player::NONE) return true;
        return false;
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Fast move legality: ZERO board copies.
    //  Replicates makeMove's legality check without allocation.
    //  Captures exempt double-three rule (matching Board::makeMove behaviour).
    // ─────────────────────────────────────────────────────────────────────────
    bool isMoveLegalFast(const Board& board, int row, int col, Player player) {
        if (!board.isValidMove(row, col)) return false;
        if (player == Player::BLACK) {
            Player opp = Player::WHITE;
            const int dirs[4][2] = {{1,0},{0,1},{1,1},{1,-1}};
            bool wouldCapture = false;
            for (const auto& d : dirs) {
                int dr = d[0], dc = d[1];
                for (int s : {1, -1}) {
                    int r1 = row+s*dr, c1 = col+s*dc;
                    int r2 = row+2*s*dr, c2 = col+2*s*dc;
                    int r3 = row+3*s*dr, c3 = col+3*s*dc;
                    if (inBounds(r1,c1) && inBounds(r2,c2) && inBounds(r3,c3)
                        && board.getCell(r1,c1) == opp
                        && board.getCell(r2,c2) == opp
                        && board.getCell(r3,c3) == player) {
                        wouldCapture = true; break;
                    }
                }
                if (wouldCapture) break;
            }
            if (!wouldCapture && board.doubleThree(player, row, col)) return false;
        }
        return true;
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Fast capture bonus: ZERO board copies.
    //  Counts pairs captured by placing at (row,col): 30000 per pair.
    //  Pattern: [me][opp][opp][me] checked in all 8 directions.
    // ─────────────────────────────────────────────────────────────────────────
    int fastCaptureBonus(const Board& board, int row, int col, Player player) {
        Player opp = opponentOf(player);
        const int dirs[4][2] = {{1,0},{0,1},{1,1},{1,-1}};
        int pairs = 0;
        for (const auto& d : dirs) {
            int dr = d[0], dc = d[1];
            for (int s : {1, -1}) {
                int r1 = row+s*dr, c1 = col+s*dc;
                int r2 = row+2*s*dr, c2 = col+2*s*dc;
                int r3 = row+3*s*dr, c3 = col+3*s*dc;
                if (inBounds(r1,c1) && inBounds(r2,c2) && inBounds(r3,c3)
                    && board.getCell(r1,c1) == opp
                    && board.getCell(r2,c2) == opp
                    && board.getCell(r3,c3) == player)
                    pairs++;
            }
        }
        return pairs * 30000;
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Fast capture vulnerability: ZERO board copies.
    //  Returns true if a stone placed at (row,col) would be immediately
    //  capturable. Mirrors Board::isCapturable treating (row,col) as placed.
    //  Pattern A: opp, [me], me, empty
    //  Pattern B: empty, me, [me], opp
    // ─────────────────────────────────────────────────────────────────────────
    bool fastIsCapturableAt(const Board& board, int row, int col, Player player) {
        Player opp = opponentOf(player);
        const int dirs[4][2] = {{1,0},{0,1},{1,1},{1,-1}};
        for (const auto& d : dirs) {
            int dr = d[0], dc = d[1];
            // Pattern A: opp(row-dr) [me](row,col) me(row+dr) empty(row+2dr)
            if (board.getCell(row-dr, col-dc) == opp
                && board.getCell(row+dr, col+dc) == player
                && board.getCell(row+2*dr, col+2*dc) == Player::NONE)
                return true;
            // Pattern B: empty(row-2dr) me(row-dr) [me](row,col) opp(row+dr)
            if (board.getCell(row-2*dr, col-2*dc) == Player::NONE
                && board.getCell(row-dr, col-dc) == player
                && board.getCell(row+dr, col+dc) == opp)
                return true;
        }
        return false;
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Fast defensive score: ZERO board copies.
    //  Uses opponent's offensive pattern score (already computed) as proxy.
    // ─────────────────────────────────────────────────────────────────────────
    int calculateDefensiveScoreFast(const Board& board, int row, int col, Player player) {
        Player opponent = opponentOf(player);
        int oppOffensive = calculateOffensiveScore(board, row, col, opponent);

        if (oppOffensive >= 1000000) return 950000;
        if (oppOffensive >= 100000)  return 90000;
        if (oppOffensive >= 10000)   return 20000;
        if (oppOffensive >= 5000)    return 8000;
        if (oppOffensive >= 500)     return 800;
        return 0;
    }

    // ─────────────────────────────────────────────────────────────────────────
    //  Slow helpers — kept for evaluateMoveDetailed / debug only (NOT hot path)
    // ─────────────────────────────────────────────────────────────────────────
    bool isMoveLegalForPlayer(const Board& board, int row, int col, Player player) {
        if (!board.isValidMove(row, col)) return false;
        Board copy(board);
        copy.currentPlayer = player;
        return copy.makeMove(row, col);
    }

    int bestOffensiveScoreForPlayer(const Board& board, Player player) {
        int best = 0;
        for (int row = 0; row < Board::SIZE; ++row) {
            for (int col = 0; col < Board::SIZE; ++col) {
                if (!isMoveLegalForPlayer(board, row, col, player)) continue;
                int score = calculateOffensiveScore(board, row, col, player)
                          + calculateCenterBonus(row, col);
                if (score > best) best = score;
            }
        }
        return best;
    }
}

void setEvaluatorDebugEnabled(bool enabled) { g_evaluatorDebugEnabled = enabled; }
bool isEvaluatorDebugEnabled()              { return g_evaluatorDebugEnabled; }

int countStonesInDirection(const Board& board, int row, int col, int dRow, int dCol, Player player) {
    int count = 1;
    int r = row + dRow, c = col + dCol;
    while (inBounds(r, c) && board.getCell(r, c) == player) { ++count; r += dRow; c += dCol; }
    r = row - dRow; c = col - dCol;
    while (inBounds(r, c) && board.getCell(r, c) == player) { ++count; r -= dRow; c -= dCol; }
    return count;
}

int countOpenEnds(const Board& board, int row, int col, int dRow, int dCol, Player player) {
    int openEnds = 0;
    int r = row + dRow, c = col + dCol;
    while (inBounds(r, c) && board.getCell(r, c) == player) { r += dRow; c += dCol; }
    if (inBounds(r, c) && board.getCell(r, c) == Player::NONE) ++openEnds;
    r = row - dRow; c = col - dCol;
    while (inBounds(r, c) && board.getCell(r, c) == player) { r -= dRow; c -= dCol; }
    if (inBounds(r, c) && board.getCell(r, c) == Player::NONE) ++openEnds;
    return openEnds;
}

LineInfo getLineInfo(const Board& board, int row, int col, int dRow, int dCol, Player player) {
    return {countStonesInDirection(board, row, col, dRow, dCol, player),
            countOpenEnds(board, row, col, dRow, dCol, player)};
}

int getPatternScore(int count, int openEnds) {
    if (count >= 5) return 1000000;
    if (count == 4 && openEnds == 2) return 100000;
    if (count == 4 && openEnds == 1) return  10000;
    if (count == 3 && openEnds == 2) return   5000;
    if (count == 3 && openEnds == 1) return    500;
    if (count == 2 && openEnds == 2) return    100;
    if (count == 2 && openEnds == 1) return     10;
    return 0;
}

int scoreDirection(const Board& board, int row, int col, int dRow, int dCol, Player player) {
    if (!isDirectionStart(board, row, col, dRow, dCol, player)) return 0;
    LineInfo info = getLineInfo(board, row, col, dRow, dCol, player);
    return getPatternScore(info.count, info.openEnds);
}

int calculateOffensiveScore(const Board& board, int row, int col, Player player) {
    if (!inBounds(row, col) || board.getCell(row, col) != Player::NONE) return 0;
    const int directions[4][2] = {{0,1},{1,0},{1,1},{1,-1}};
    int total = 0;
    for (const auto& dir : directions)
        total += scoreDirection(board, row, col, dir[0], dir[1], player);
    total += calculateCenterBonus(row, col);
    return total;
}

int calculateDefensiveScore(const Board& board, int row, int col, Player player) {
    if (!inBounds(row, col) || board.getCell(row, col) != Player::NONE) return 0;
    Player opponent = opponentOf(player);
    int oppOffensive = calculateOffensiveScore(board, row, col, opponent);
    Board copy(board);
    copy.currentPlayer = opponent;
    bool oppWin = copy.makeMove(row, col) && (copy.getWinner() == opponent || oppOffensive >= 1000000);
    if (oppWin || oppOffensive >= 1000000) return 950000;
    if (oppOffensive >= 100000) return 90000;
    if (oppOffensive >= 10000) return 20000;
    if (oppOffensive >= 5000)  return 8000;
    if (oppOffensive >= 500)   return 800;
    return 0;
}

int calculateCenterBonus(int row, int col) {
    const int cr = Board::SIZE / 2, cc = Board::SIZE / 2;
    int dist = std::abs(row - cr) + std::abs(col - cc);
    return (dist <= 4) ? 5 * (5 - dist) : 0;
}

int checkCaptureVulnerability(const Board& board, int row, int col, Player player,
                               int offensiveScore, int defensiveScore) {
    if (!isMoveLegalForPlayer(board, row, col, player)) return 0;
    Board copy(board);
    copy.currentPlayer = player;
    copy.makeMove(row, col);
    bool immediateWin = copy.getWinner() == player;
    if (immediateWin || offensiveScore >= 1000000 || defensiveScore >= 900000) return 0;
    for (int r = 0; r < Board::SIZE; ++r)
        for (int c = 0; c < Board::SIZE; ++c)
            if (copy.getCell(r, c) == player && copy.isCapturable(player, r, c) != 0)
                return 50000;
    return 0;
}

int calculateCaptureBonus(const Board& board, int row, int col, Player player) {
    if (!isMoveLegalForPlayer(board, row, col, player)) return 0;
    Board copy(board);
    copy.currentPlayer = player;
    int before = (player == Player::BLACK) ? copy.blackStonesCaptured : copy.whiteStonesCaptured;
    copy.makeMove(row, col);
    int after  = (player == Player::BLACK) ? copy.blackStonesCaptured : copy.whiteStonesCaptured;
    int capturedStones = after - before;
    if (capturedStones <= 0) return 0;
    return (capturedStones / 2) * 30000;
}

int calculateOpponentThreatPenalty(const Board& board, int row, int col, Player player,
                                    int offensiveScore, int defensiveScore) {
    if (!isMoveLegalForPlayer(board, row, col, player)) return 0;
    Board copy(board);
    copy.currentPlayer = player;
    copy.makeMove(row, col);
    if (copy.getWinner() == player || offensiveScore >= 1000000 || defensiveScore >= 900000) return 0;
    Player opponent = opponentOf(player);
    int opponentBest = bestOffensiveScoreForPlayer(copy, opponent);
    if (opponentBest >= 100000) return 80000;
    return 0;
}

std::vector<std::pair<int,int>> getLegalMoves(const Board& board) {
    std::vector<std::pair<int,int>> moves;
    for (int row = 0; row < Board::SIZE; ++row)
        for (int col = 0; col < Board::SIZE; ++col)
            if (board.isValidMove(row, col))
                moves.push_back({row, col});
    return moves;
}

MoveScoreBreakdown evaluateMoveDetailed(const Board& board, int row, int col, Player player) {
    MoveScoreBreakdown details{};
    details.offensiveScore        = calculateOffensiveScore(board, row, col, player);
    details.defensiveScore        = calculateDefensiveScore(board, row, col, player);
    details.centerBonus           = calculateCenterBonus(row, col);
    details.captureBonus          = calculateCaptureBonus(board, row, col, player);
    details.capturePenalty        = checkCaptureVulnerability(board, row, col, player,
                                        details.offensiveScore, details.defensiveScore);
    details.opponentThreatPenalty = calculateOpponentThreatPenalty(board, row, col, player,
                                        details.offensiveScore, details.defensiveScore);
    Board copy(board);
    copy.currentPlayer = player;
    details.immediateWin = copy.makeMove(row, col) && copy.getWinner() == player;
    details.finalScore = details.offensiveScore + details.defensiveScore + details.captureBonus
        - details.capturePenalty - details.opponentThreatPenalty;
    return details;
}

// ─────────────────────────────────────────────────────────────────────────────
//  getRankedMoves — OPTIMIZED: zero board copies in hot path
//
//  Previous: evaluated each candidate with evaluateMoveDetailed() which called
//  calculateOpponentThreatPenalty() -> bestOffensiveScoreForPlayer() ->
//  isMoveLegalForPlayer() * 361 cells = ~18,200 board copies on late-game boards
//  (observed: 912ms at move 38).
//
//  New: all-fast zero-copy helpers throughout. Sub-10ms for any board state.
// ─────────────────────────────────────────────────────────────────────────────
std::vector<ScoredMove> getRankedMoves(const Board& board, Player player) {
    std::vector<ScoredMove> ranked;
    ranked.reserve(64);

    bool hasStone = boardHasAnyStone(board);

    for (int row = 0; row < Board::SIZE; ++row) {
        for (int col = 0; col < Board::SIZE; ++col) {
            if (!board.isValidMove(row, col)) continue;
            if (hasStone && !hasNearbyStone(board, row, col, 2)) continue;
            if (!isMoveLegalFast(board, row, col, player)) continue;

            // ── Fast path: zero board copies ─────────────────────────────
            int offScore = calculateOffensiveScore(board, row, col, player);
            int defScore = calculateDefensiveScoreFast(board, row, col, player);
            int capBonus = fastCaptureBonus(board, row, col, player);

            // Capture penalty suppressed for winning/blocking moves
            int capPenalty = 0;
            if (offScore < 1000000 && defScore < 900000 && capBonus == 0) {
                if (fastIsCapturableAt(board, row, col, player)) capPenalty = 50000;
            }

            ranked.push_back({row, col, offScore + defScore + capBonus - capPenalty});
        }
    }

    // Empty-board fallback: play center
    if (!hasStone && ranked.empty()) {
        int c = Board::SIZE / 2;
        ranked.push_back({c, c, calculateOffensiveScore(board, c, c, player)});
    }

    std::sort(ranked.begin(), ranked.end(), [](const ScoredMove& l, const ScoredMove& r) {
        if (l.score != r.score) return l.score > r.score;
        if (l.row   != r.row)   return l.row   < r.row;
        return l.col < r.col;
    });

    if (g_evaluatorDebugEnabled)
        std::cout << "[EVAL] ranked " << ranked.size() << " candidates (fast path)\n";

    return ranked;
}

void debugRankedMoves(const Board& board, Player player, int limit) {
    std::vector<ScoredMove> ranked = getRankedMoves(board, player);
    int shown = std::min(static_cast<int>(ranked.size()), limit);
    std::cout << "\n========== RANKED MOVES FOR " << playerName(player) << " ==========\n";
    std::cout << "Rank#  Pos        Score\n";
    std::cout << "-----  ---------  -----------\n";
    for (int i = 0; i < shown; ++i)
        std::cout << "  " << (i+1) << ".   (" << ranked[i].row << "," << ranked[i].col << ")    " << ranked[i].score << "\n";
    std::cout << "==========================================\n";
}
