#include "GUI.hpp"
#include "../core/Heuristic.hpp"
#include "../core/AI.hpp"
#include <algorithm>
#include <cmath>
#include <cctype>
#include <iomanip>
#include <iostream>
#include <sstream>

GUI::GUI(Board& b)
    : board(b), window(nullptr), renderer(nullptr), running(false),
      gameMode(GameMode::FRIEND),
      showModeConfirmationModal(false), pendingGameMode(GameMode::FRIEND),
      lastAiTimeMs(0.0), lastAiNodes(0), lastAiDepth(4),
      showHint(false), hintRow(-1), hintCol(-1),
      moveCount(0), lastMoveRow(-1), lastMoveCol(-1), startTicks(0),
      blackWins(0), whiteWins(0), gameEndHandled(false), lastWinnerHandled(Player::NONE) {}

GUI::~GUI() {
    // Wait for any running threads before destroying
    if (aiThread.joinable()) {
        aiThread.join();
    }
    if (hintThread.joinable()) {
        hintThread.join();
    }
    if (renderer) SDL_DestroyRenderer(renderer);
    if (window)   SDL_DestroyWindow(window);
    SDL_Quit();
}

bool GUI::init() {
    if (SDL_Init(SDL_INIT_VIDEO) < 0) {
        std::cerr << "SDL could not initialize! SDL_Error: " << SDL_GetError() << std::endl;
        return false;
    }

    SDL_SetHint(SDL_HINT_RENDER_SCALE_QUALITY, "1");

    window = SDL_CreateWindow("Gomoku - Pro Edition",
                             SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
                             WINDOW_WIDTH, WINDOW_HEIGHT, SDL_WINDOW_SHOWN);
    if (!window) {
        std::cerr << "Window could not be created! SDL_Error: " << SDL_GetError() << std::endl;
        return false;
    }

    renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC);
    if (!renderer) {
        std::cerr << "Renderer could not be created! SDL_Error: " << SDL_GetError() << std::endl;
        return false;
    }

    SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
    startTicks = SDL_GetTicks();
    return true;
}

void GUI::updateWinState() {
    if (!gameEndHandled && board.isGameOver()) {
        Player winner = board.getWinner();
        if (winner == Player::BLACK) {
            blackWins++;
            lastWinnerHandled = Player::BLACK;
            gameEndHandled = true;
        } else if (winner == Player::WHITE) {
            whiteWins++;
            lastWinnerHandled = Player::WHITE;
            gameEndHandled = true;
        }
    }
}

void GUI::run() {
    running = true;
    while (running) {
        handleEvents();
        // Apply AI / hint results if ready (non-blocking check)
        applyPendingAIResult();
        applyPendingHintResult();
        updateWinState();
        render();
        SDL_Delay(8);
    }
}

// ─── AI Threading ────────────────────────────────────────────────────────────

// ─── AI Threading ────────────────────────────────────────────────────────────

void GUI::launchAIThread(const Board& snapshot) {
    uint32_t currentGen = ++aiGen;
    aiRunning = true;
    aiResultReady = false;
    if (aiThread.joinable()) aiThread.join();
    aiThread = std::thread([this, snapshot, currentGen]() {
        AISearchResult res = searchBestMove(snapshot, 3);
        std::lock_guard<std::mutex> lock(aiMutex);
        if (aiGen.load() == currentGen) {
            aiResult = res;
            aiResultReady = true;
        }
        aiRunning = false;
    });
}

void GUI::launchHintThread(const Board& snapshot) {
    uint32_t currentGen = ++hintGen;
    hintRunning = true;
    hintResultReady = false;
    if (hintThread.joinable()) hintThread.join();
    hintThread = std::thread([this, snapshot, currentGen]() {
        AISearchResult res = searchBestMove(snapshot, 3);
        std::lock_guard<std::mutex> lock(hintMutex);
        if (hintGen.load() == currentGen) {
            hintResult = res;
            hintResultReady = true;
        }
        hintRunning = false;
    });
}

void GUI::applyPendingAIResult() {
    if (!aiResultReady.load()) return;

    std::lock_guard<std::mutex> lock(aiMutex);
    aiResultReady = false;

    int row = aiResult.row;
    int col = aiResult.col;
    lastAiTimeMs = aiResult.searchTimeMs;
    lastAiNodes  = aiResult.nodesEvaluated;
    lastAiDepth  = aiResult.depthUsed;

    if (row < 0 || col < 0) return;
    if (board.isGameOver()) return;

    if (board.makeMove(row, col)) {
        moveCount++;
        lastMoveRow = row;
        lastMoveCol = col;
        moveHistory.push_back(std::make_tuple(row, col));
        showHint = false;
    }
}

void GUI::applyPendingHintResult() {
    if (!hintResultReady.load()) return;

    std::lock_guard<std::mutex> lock(hintMutex);
    hintResultReady = false;

    hintRow = hintResult.row;
    hintCol = hintResult.col;
    lastAiTimeMs = hintResult.searchTimeMs;
    lastAiNodes  = hintResult.nodesEvaluated;
    lastAiDepth  = hintResult.depthUsed;
    showHint = (hintRow >= 0 && hintCol >= 0);
}

void GUI::performUndo() {
    aiGen++;
    hintGen++;
    aiResultReady = false;
    hintResultReady = false;

    if (gameMode == GameMode::FRIEND) {
        if (board.canUndo()) {
            if (board.undoLastMove()) {
                if (!moveHistory.empty()) moveHistory.pop_back();
            }
        }
    } else { // GameMode::AI
        // In AI mode, Black is human. Undo until current player is BLACK or board is empty.
        while (board.canUndo()) {
            if (board.undoLastMove()) {
                if (!moveHistory.empty()) moveHistory.pop_back();
            } else {
                break;
            }
            if (board.getCurrentPlayer() == Player::BLACK) {
                break;
            }
        }
    }

    moveCount = static_cast<int>(moveHistory.size());
    if (!moveHistory.empty()) {
        const auto& last = moveHistory.back();
        lastMoveRow = std::get<0>(last);
        lastMoveCol = std::get<1>(last);
    } else {
        lastMoveRow = -1;
        lastMoveCol = -1;
    }
    showHint = false;
    if (gameEndHandled && !board.isGameOver()) {
        if (lastWinnerHandled == Player::BLACK && blackWins > 0) {
            blackWins--;
        } else if (lastWinnerHandled == Player::WHITE && whiteWins > 0) {
            whiteWins--;
        }
        gameEndHandled = false;
        lastWinnerHandled = Player::NONE;
    }
}

// ─── Event Handling ───────────────────────────────────────────────────────────

void GUI::handleEvents() {
    SDL_Event event;
    while (SDL_PollEvent(&event)) {
        if (event.type == SDL_QUIT) {
            running = false;
        } else if (event.type == SDL_KEYDOWN) {
            if (showModeConfirmationModal) {
                if (event.key.keysym.sym == SDLK_ESCAPE) {
                    showModeConfirmationModal = false;
                } else if (event.key.keysym.sym == SDLK_RETURN || event.key.keysym.sym == SDLK_KP_ENTER) {
                    gameMode = pendingGameMode;
                    aiGen++; hintGen++;
                    aiResultReady = false; hintResultReady = false;
                    board.reset();
                    moveCount = 0; lastMoveRow = -1; lastMoveCol = -1;
                    moveHistory.clear();
                    showModeConfirmationModal = false;
                    showHint = false;
                    gameEndHandled = false;
                    lastWinnerHandled = Player::NONE;
                }
            } else {
                if ((event.key.keysym.sym == SDLK_z && (event.key.keysym.mod & KMOD_CTRL)) ||
                    event.key.keysym.sym == SDLK_u) {
                    performUndo();
                }
            }
        } else if (event.type == SDL_MOUSEBUTTONDOWN && event.button.button == SDL_BUTTON_LEFT) {
            int x = event.button.x;
            int y = event.button.y;

            // ── Modal ──
            if (showModeConfirmationModal) {
                int modalW = 460, modalH = 200;
                int modalX = (WINDOW_WIDTH - modalW) / 2;
                int modalY = (WINDOW_HEIGHT - modalH) / 2;
                int btnW = 150, btnH = 40;
                int btnY = modalY + 135;
                int yesX = modalX + modalW / 2 - btnW - 15;
                int noX  = modalX + modalW / 2 + 15;

                if (x >= yesX && x <= yesX + btnW && y >= btnY && y <= btnY + btnH) {
                    gameMode = pendingGameMode;
                    aiGen++; hintGen++;
                    aiResultReady = false; hintResultReady = false;
                    board.reset();
                    moveCount = 0; lastMoveRow = -1; lastMoveCol = -1;
                    moveHistory.clear();
                    showModeConfirmationModal = false;
                    showHint = false;
                    gameEndHandled = false;
                    lastWinnerHandled = Player::NONE;
                } else if (x >= noX && x <= noX + btnW && y >= btnY && y <= btnY + btnH) {
                    showModeConfirmationModal = false;
                } else if (x < modalX || x > modalX + modalW || y < modalY || y > modalY + modalH) {
                    showModeConfirmationModal = false;
                }
                continue;
            }

            // ── Sidebar buttons ──
            int btnX = BOARD_AREA_SIZE + 25;
            int btnW = SIDEBAR_WIDTH - 50;
            int modeY = WINDOW_HEIGHT - 240;
            int modeH = 34;
            int hintBtnY = modeY + 80;
            int hintH = 36;
            int undoY = WINDOW_HEIGHT - 116;
            int undoH = 40;
            int restartY = WINDOW_HEIGHT - 66;
            int restartH = 40;

            // VS FRIEND
            if (x >= btnX && x <= btnX + btnW && y >= modeY && y <= modeY + modeH) {
                if (gameMode != GameMode::FRIEND) {
                    pendingGameMode = GameMode::FRIEND;
                    showModeConfirmationModal = true;
                }
                continue;
            }
            // VS AI
            if (x >= btnX && x <= btnX + btnW && y >= modeY + 38 && y <= modeY + 38 + modeH) {
                if (gameMode != GameMode::AI) {
                    pendingGameMode = GameMode::AI;
                    showModeConfirmationModal = true;
                }
                continue;
            }
            // HINT
            if (x >= btnX && x <= btnX + btnW && y >= hintBtnY && y <= hintBtnY + hintH) {
                if (!board.isGameOver() && !hintRunning.load()) {
                    launchHintThread(board);
                }
                continue;
            }
            // UNDO
            if (x >= btnX && x <= btnX + btnW && y >= undoY && y <= undoY + undoH) {
                performUndo();
                continue;
            }
            // RESTART
            if (x >= btnX && x <= btnX + btnW && y >= restartY && y <= restartY + restartH) {
                aiGen++; hintGen++;
                aiResultReady = false; hintResultReady = false;
                board.reset();
                moveCount = 0; lastMoveRow = -1; lastMoveCol = -1;
                moveHistory.clear();
                showHint = false;
                gameEndHandled = false;
                lastWinnerHandled = Player::NONE;
                continue;
            }

            // ── Board click (human move) ──
            // Block if AI is thinking or game is over
            if (aiRunning.load() || board.isGameOver()) continue;

            // In AI mode, only allow Black (human) to play
            if (gameMode == GameMode::AI && board.getCurrentPlayer() != Player::BLACK) continue;

            int boardX = x - BOARD_PADDING;
            int boardY = y - BOARD_PADDING;
            int col = (boardX + CELL_SIZE / 2) / CELL_SIZE;
            int row = (boardY + CELL_SIZE / 2) / CELL_SIZE;

            if (row >= 0 && row < Board::SIZE && col >= 0 && col < Board::SIZE) {
                int intersectionX = BOARD_PADDING + col * CELL_SIZE;
                int intersectionY = BOARD_PADDING + row * CELL_SIZE;
                double dist = std::sqrt(std::pow(x - intersectionX, 2) + std::pow(y - intersectionY, 2));

                if (dist <= 18.0) {
                    if (board.makeMove(row, col)) {
                        moveCount++;
                        lastMoveRow = row; lastMoveCol = col;
                        moveHistory.push_back(std::make_tuple(row, col));
                        showHint = false;

                        // Trigger AI response asynchronously
                        if (gameMode == GameMode::AI && !board.isGameOver()) {
                            launchAIThread(board);
                        }
                    }
                }
            }
        }
    }
}

void GUI::render() {
    SDL_SetRenderDrawColor(renderer, 9, 10, 16, 255);
    SDL_RenderClear(renderer);

    drawBoard();
    drawStones();
    drawLastMoveMarker();
    drawHintMarker();
    drawCoordinateLabels();
    drawSidebar();

    if (showModeConfirmationModal) drawConfirmationModal();

    SDL_RenderPresent(renderer);
}

// ─── Board ───────────────────────────────────────────────────────────────────

void GUI::drawBoard() {
    // Outer mahogany wooden frame
    drawRoundedRect(4, 4, BOARD_AREA_SIZE - 8, BOARD_AREA_SIZE - 8, 12, SDL_Color{50, 28, 14, 255});
    drawRoundedRectOutline(4, 4, BOARD_AREA_SIZE - 8, BOARD_AREA_SIZE - 8, 12, 3, SDL_Color{30, 16, 8, 255});

    // Rich warm wooden Goban surface
    drawRoundedRect(14, 14, BOARD_AREA_SIZE - 28, BOARD_AREA_SIZE - 28, 8, SDL_Color{190, 130, 70, 255});

    // Realistic wood grain horizontal texture bands
    for (int y = 14; y < BOARD_AREA_SIZE - 14; y += 4) {
        int phase = (y * 3) % 80;
        int mod = (phase < 40) ? phase : 80 - phase;
        SDL_SetRenderDrawColor(renderer, 172 + mod / 4, 114 + mod / 5, 54 + mod / 6, 255);
        SDL_Rect band = {14, y, BOARD_AREA_SIZE - 28, 4};
        SDL_RenderFillRect(renderer, &band);
    }

    // Inner board border line
    drawRoundedRectOutline(BOARD_PADDING - 6, BOARD_PADDING - 6,
                           (Board::SIZE - 1) * CELL_SIZE + 12, (Board::SIZE - 1) * CELL_SIZE + 12,
                           4, 2, SDL_Color{45, 24, 10, 230});

    // Grid lines (crisp dark wood grain lines)
    SDL_SetRenderDrawColor(renderer, 40, 22, 10, 240);
    for (int i = 0; i < Board::SIZE; ++i) {
        int pos = BOARD_PADDING + i * CELL_SIZE;
        SDL_RenderDrawLine(renderer, pos, BOARD_PADDING, pos, BOARD_PADDING + (Board::SIZE - 1) * CELL_SIZE);
        SDL_RenderDrawLine(renderer, BOARD_PADDING, pos, BOARD_PADDING + (Board::SIZE - 1) * CELL_SIZE, pos);
    }

    // Star points (hoshi) - 9 classic Go board dots
    int starCoords[3] = {3, 9, 15};
    for (int r : starCoords) {
        for (int c : starCoords) {
            int cx = BOARD_PADDING + c * CELL_SIZE;
            int cy = BOARD_PADDING + r * CELL_SIZE;
            drawDisk(cx, cy, 4, SDL_Color{35, 18, 8, 255});
        }
    }
}

// ─── Stones ──────────────────────────────────────────────────────────────────

void GUI::drawStones() {
    for (int r = 0; r < Board::SIZE; ++r) {
        for (int c = 0; c < Board::SIZE; ++c) {
            Player p = board.getCell(r, c);
            if (p != Player::NONE) {
                int cx = BOARD_PADDING + c * CELL_SIZE;
                int cy = BOARD_PADDING + r * CELL_SIZE;
                drawStone(cx, cy, 17, p);
            }
        }
    }
}

// ─── Last move marker ────────────────────────────────────────────────────────

void GUI::drawLastMoveMarker() {
    if (lastMoveRow < 0 || lastMoveCol < 0) return;
    Player p = board.getCell(lastMoveRow, lastMoveCol);
    if (p == Player::NONE) return;

    int cx = BOARD_PADDING + lastMoveCol * CELL_SIZE;
    int cy = BOARD_PADDING + lastMoveRow * CELL_SIZE;

    Uint32 t = SDL_GetTicks() - startTicks;
    float pulse = 0.5f + 0.5f * std::sin(t / 200.0f);
    Uint8 alpha = (Uint8)(180 + 75 * pulse);

    drawRing(cx, cy, 18, 2, SDL_Color{255, 255, 255, alpha});
    drawRing(cx, cy, 10, 2, SDL_Color{255, 255, 255, alpha});
}

// ─── Hint marker ─────────────────────────────────────────────────────────────

void GUI::drawHintMarker() {
    if (hintRunning.load()) {
        Uint32 t = SDL_GetTicks() - startTicks;
        float pulse = 0.5f + 0.5f * std::sin(t / 150.0f);
        Uint8 alpha = (Uint8)(180 + 75 * pulse);
        drawTextCentered("THINKING...", BOARD_AREA_SIZE / 2, 14, 1, SDL_Color{0, 220, 240, alpha});
        return;
    }

    if (!showHint || hintRow < 0 || hintCol < 0) return;

    int cx = BOARD_PADDING + hintCol * CELL_SIZE;
    int cy = BOARD_PADDING + hintRow * CELL_SIZE;

    Uint32 t = SDL_GetTicks() - startTicks;
    float pulse = 0.5f + 0.5f * std::sin(t / 200.0f);
    Uint8 alpha = (Uint8)(180 + 75 * pulse);

    // Glowing cyan/teal target rings
    drawRing(cx, cy, 18, 3, SDL_Color{0, 230, 245, alpha});
    drawRing(cx, cy, 10, 2, SDL_Color{50, 245, 255, alpha});
    drawDisk(cx, cy, 4, SDL_Color{220, 255, 255, 255});
    drawTextCentered("HINT", cx, cy - 26, 1, SDL_Color{0, 230, 245, 255});
}

// ─── Coordinate labels ──────────────────────────────────────────────────────

void GUI::drawCoordinateLabels() {
    std::string goLetters = "ABCDEFGHJKLMNOPQRST";
    SDL_Color labelColor = {75, 42, 16, 240};

    for (int i = 0; i < Board::SIZE; ++i) {
        int cx = BOARD_PADDING + i * CELL_SIZE;
        std::string letter(1, goLetters[i]);
        drawTextCentered(letter, cx, BOARD_PADDING - 22, 1, labelColor);

        int cy = BOARD_PADDING + i * CELL_SIZE;
        std::string numStr = std::to_string(Board::SIZE - i);
        drawTextRight(numStr, BOARD_PADDING - 10, cy - 3, 1, labelColor);
    }
}

// ─── Sidebar ─────────────────────────────────────────────────────────────────

void GUI::drawSidebar() {
    int sx = BOARD_AREA_SIZE;
    SDL_Rect sidebarRect = {sx, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT};
    SDL_SetRenderDrawColor(renderer, 13, 16, 26, 255);
    SDL_RenderFillRect(renderer, &sidebarRect);

    SDL_SetRenderDrawColor(renderer, 38, 48, 72, 255);
    SDL_RenderDrawLine(renderer, sx, 0, sx, WINDOW_HEIGHT);
    SDL_RenderDrawLine(renderer, sx + 1, 0, sx + 1, WINDOW_HEIGHT);

    int cx = sx + SIDEBAR_WIDTH / 2;
    int py = 24;

    // ── Title ──
    drawTextCentered("GOMOKU", cx, py, 3, SDL_Color{248, 250, 252, 255});
    py += 26;
    drawTextCentered("PRO EDITION  19x19", cx, py, 1, SDL_Color{100, 116, 139, 255});
    py += 18;
    drawRoundedRect(sx + 25, py, SIDEBAR_WIDTH - 50, 2, 1, SDL_Color{30, 41, 59, 255});
    py += 16;

    // ── AI thinking indicator ──
    if (aiRunning.load()) {
        Uint32 t = SDL_GetTicks() - startTicks;
        float pulse = 0.5f + 0.5f * std::sin(t / 150.0f);
        Uint8 alpha = (Uint8)(180 + 75 * pulse);
        drawRoundedRect(sx + 25, py, SIDEBAR_WIDTH - 50, 32, 6, SDL_Color{24, 40, 70, 255});
        drawRoundedRectOutline(sx + 25, py, SIDEBAR_WIDTH - 50, 32, 6, 1, SDL_Color{56, 189, 248, alpha});
        drawTextCentered("AI IS THINKING...", cx, py + 12, 1, SDL_Color{56, 189, 248, alpha});
        py += 44;
    }

    // ── Turn / Victory Card ──
    if (board.getWinner() != Player::NONE) {
        std::string winStr = (board.getWinner() == Player::BLACK) ? "BLACK WINS!" : "WHITE WINS!";
        SDL_Color accent = (board.getWinner() == Player::BLACK) ? SDL_Color{245, 158, 11, 255} : SDL_Color{56, 189, 248, 255};
        drawRoundedRect(sx + 25, py, SIDEBAR_WIDTH - 50, 54, 8, SDL_Color{24, 30, 48, 255});
        drawRoundedRectOutline(sx + 25, py, SIDEBAR_WIDTH - 50, 54, 8, 2, accent);
        drawTextCentered("VICTORY", cx, py + 9, 1, SDL_Color{148, 163, 184, 255});
        drawStone(cx - 75, py + 34, 9, board.getWinner());
        drawText(winStr, cx - 55, py + 28, 1, accent);
        py += 68;
    } else {
        Player curP = board.getCurrentPlayer();
        SDL_Color borderCol = (curP == Player::BLACK)
            ? SDL_Color{245, 158, 11, 220} : SDL_Color{56, 189, 248, 220};
        drawRoundedRect(sx + 25, py, SIDEBAR_WIDTH - 50, 54, 8, SDL_Color{20, 25, 40, 255});
        drawRoundedRectOutline(sx + 25, py, SIDEBAR_WIDTH - 50, 54, 8, 1, borderCol);
        drawTextCentered("CURRENT TURN", cx, py + 9, 1, SDL_Color{148, 163, 184, 255});
        
        std::string turnLabel;
        if (curP == Player::BLACK)
            turnLabel = "BLACK (HUMAN)";
        else
            turnLabel = (gameMode == GameMode::AI) ? "WHITE (AI)" : "WHITE (FRIEND)";
            
        SDL_Color turnCol = (curP == Player::BLACK) ? SDL_Color{245, 158, 11, 255} : SDL_Color{56, 189, 248, 255};
        
        int labelW = (int)turnLabel.length() * 6 - 2;
        int totalW = 24 + labelW;
        int startX = cx - totalW / 2;
        drawStone(startX + 8, py + 34, 9, curP);
        drawText(turnLabel, startX + 24, py + 28, 1, turnCol);
        py += 68;
    }

    // ── Match Scoreboard ──
    {
        drawRoundedRect(sx + 25, py, SIDEBAR_WIDTH - 50, 54, 8, SDL_Color{18, 24, 38, 255});
        drawRoundedRectOutline(sx + 25, py, SIDEBAR_WIDTH - 50, 54, 8, 1, SDL_Color{56, 189, 248, 140});
        drawTextCentered("MATCH SCOREBOARD", cx, py + 9, 1, SDL_Color{148, 163, 184, 255});
        
        drawStone(sx + 45, py + 34, 9, Player::BLACK);
        drawText("BLACK: " + std::to_string(blackWins), sx + 60, py + 28, 1, SDL_Color{245, 158, 11, 255});
        
        drawTextCentered("VS", cx, py + 28, 1, SDL_Color{148, 163, 184, 255});
        
        drawStone(sx + 195, py + 34, 9, Player::WHITE);
        drawText("WHITE: " + std::to_string(whiteWins), sx + 210, py + 28, 1, SDL_Color{56, 189, 248, 255});
        py += 68;
    }
    
    // ── Captures ──
    {
        drawRoundedRect(sx + 25, py, SIDEBAR_WIDTH - 50, 54, 8, SDL_Color{20, 25, 40, 255});
        drawRoundedRectOutline(sx + 25, py, SIDEBAR_WIDTH - 50, 54, 8, 1, SDL_Color{38, 48, 72, 255});
        drawTextCentered("CAPTURED STONES", cx, py + 9, 1, SDL_Color{148, 163, 184, 255});
        
        drawStone(sx + 45, py + 34, 9, Player::BLACK);
        drawText("BLACK: " + std::to_string(board.blackStonesCaptured) + "/10", sx + 60, py + 28, 1, SDL_Color{226, 232, 240, 255});
        
        drawStone(sx + 195, py + 34, 9, Player::WHITE);
        drawText("WHITE: " + std::to_string(board.whiteStonesCaptured) + "/10", sx + 210, py + 28, 1, SDL_Color{226, 232, 240, 255});
        py += 68;
    }

    // ── AI Timer ──
    {
        drawRoundedRect(sx + 25, py, SIDEBAR_WIDTH - 50, 40, 8, SDL_Color{18, 22, 36, 255});
        drawRoundedRectOutline(sx + 25, py, SIDEBAR_WIDTH - 50, 40, 8, 1, SDL_Color{56, 189, 248, 180});
        std::ostringstream ss;
        ss << "AI TIMER: " << std::fixed << std::setprecision(1) << lastAiTimeMs << " MS";
        drawTextCentered(ss.str(), cx, py + 14, 1, SDL_Color{56, 189, 248, 255});
        py += 54;
    }

    // ── Move counter ──
    {
        std::string mStr = "MOVES: " + std::to_string(moveCount);
        if (lastMoveRow >= 0 && lastMoveCol >= 0) {
            std::string goLetters = "ABCDEFGHJKLMNOPQRST";
            mStr += "   LAST: ";
            mStr += goLetters[lastMoveCol];
            mStr += std::to_string(Board::SIZE - lastMoveRow);
        }
        drawTextCentered(mStr, cx, py, 1, SDL_Color{203, 213, 225, 255});
        py += 18;
    }

    // ── Buttons ──
    int btnX = sx + 25;
    int btnW = SIDEBAR_WIDTH - 50;
    int modeY = WINDOW_HEIGHT - 240;
    int modeH = 34;
    int hintBtnY = modeY + 80;
    int hintH = 36;
    int undoY = WINDOW_HEIGHT - 116;
    int restartY = WINDOW_HEIGHT - 66;
    int btnH = 40;

    int mx, my;
    SDL_GetMouseState(&mx, &my);

    bool friendHov = (mx >= btnX && mx <= btnX+btnW && my >= modeY && my <= modeY+modeH);
    bool aiHov     = (mx >= btnX && mx <= btnX+btnW && my >= modeY+38 && my <= modeY+38+modeH);
    bool hintHov   = (mx >= btnX && mx <= btnX+btnW && my >= hintBtnY && my <= hintBtnY+hintH);
    bool undoHov    = (mx >= btnX && mx <= btnX+btnW && my >= undoY && my <= undoY+btnH);
    bool restartHov = (mx >= btnX && mx <= btnX+btnW && my >= restartY && my <= restartY+btnH);

    SDL_Color friendBase  = (gameMode==GameMode::FRIEND) ? SDL_Color{30,64,110,255} : SDL_Color{24,30,48,255};
    SDL_Color aiBase      = (gameMode==GameMode::AI)     ? SDL_Color{30,64,110,255} : SDL_Color{24,30,48,255};

    drawButton("VS FRIEND",           btnX, modeY,      btnW, modeH, friendBase,          {40,85,145,255}, friendHov, (gameMode==GameMode::FRIEND)?SDL_Color{56,189,248,255}:SDL_Color{148,163,184,255});
    drawButton("VS AI",               btnX, modeY+38,   btnW, modeH, aiBase,               {40,85,145,255}, aiHov,     (gameMode==GameMode::AI)?SDL_Color{56,189,248,255}:SDL_Color{148,163,184,255});

    // Hint button: dimmed while computing
    SDL_Color hintBase = hintRunning.load() ? SDL_Color{14,80,52,255} : SDL_Color{16,120,80,255};
    drawButton(hintRunning.load() ? "THINKING..." : "SUGGEST MOVE (HINT)", btnX, hintBtnY, btnW, modeH, hintBase, {22,160,105,255}, hintHov, SDL_Color{236,253,245,255});

    drawButton("UNDO LAST MOVE",      btnX, undoY,      btnW, btnH, {45,48,68,255},   {65,70,98,255},   undoHov,    SDL_Color{245,158,11,255});
    drawButton("RESTART GAME",        btnX, restartY,   btnW, btnH, {35,38,55,255},   {180,30,60,255},  restartHov, SDL_Color{248,250,252,255});
}

// ─── Confirmation Modal ──────────────────────────────────────────────────────

void GUI::drawConfirmationModal() {
    int modalW = 460, modalH = 200;
    int modalX = (WINDOW_WIDTH - modalW) / 2;
    int modalY = (WINDOW_HEIGHT - modalH) / 2;

    SDL_SetRenderDrawColor(renderer, 0, 0, 0, 210);
    SDL_Rect overlay = {0, 0, WINDOW_WIDTH, WINDOW_HEIGHT};
    SDL_RenderFillRect(renderer, &overlay);

    drawRoundedRect(modalX, modalY, modalW, modalH, 10, SDL_Color{20, 25, 40, 255});
    drawRoundedRectOutline(modalX, modalY, modalW, modalH, 10, 2, SDL_Color{56, 189, 248, 255});

    int cx = modalX + modalW / 2;
    drawTextCentered("CONFIRM MODE SWITCH", cx, modalY + 20, 2, SDL_Color{248, 250, 252, 255});
    drawRoundedRect(modalX + 24, modalY + 52, modalW - 48, 2, 1, SDL_Color{38, 48, 72, 255});

    std::string modeStr = (pendingGameMode == GameMode::AI) ? "HUMAN vs AI" : "HUMAN vs FRIEND";
    drawTextCentered("Switch to " + modeStr + "?", cx, modalY + 70, 1, SDL_Color{226, 232, 240, 255});
    drawTextCentered("The current game will restart.", cx, modalY + 92, 1, SDL_Color{148, 163, 184, 255});

    int mx, my;
    SDL_GetMouseState(&mx, &my);
    int btnW = 150, btnH = 40;
    int btnY = modalY + 135;
    int yesX = cx - btnW - 15;
    int noX  = cx + 15;

    bool yesHov = (mx >= yesX && mx <= yesX+btnW && my >= btnY && my <= btnY+btnH);
    bool noHov  = (mx >= noX  && mx <= noX +btnW && my >= btnY && my <= btnY+btnH);

    drawButton("YES, RESTART", yesX, btnY, btnW, btnH, {16,120,80,255}, {22,160,105,255}, yesHov, SDL_Color{236,253,245,255});
    drawButton("CANCEL",       noX,  btnY, btnW, btnH, {45,48,68,255},  {65,70,98,255},   noHov,  SDL_Color{248,250,252,255});
}

// ─── Button ──────────────────────────────────────────────────────────────────

void GUI::drawButton(const std::string& label, int x, int y, int w, int h,
                     SDL_Color baseColor, SDL_Color hoverColor, bool hovered, SDL_Color textColor) {
    drawRoundedRect(x, y, w, h, 6, hovered ? hoverColor : baseColor);
    SDL_Color borderCol = hovered ? SDL_Color{56, 189, 248, 220} : SDL_Color{50, 60, 85, 200};
    drawRoundedRectOutline(x, y, w, h, 6, 1, borderCol);
    drawTextCentered(label, x + w / 2, y + (h - 7) / 2, 1, hovered ? SDL_Color{255,255,255,255} : textColor);
}

// ─── Low-level graphics helpers ───────────────────────────────────────────────

void GUI::drawDisk(int centerX, int centerY, int radius, SDL_Color color) {
    SDL_SetRenderDrawColor(renderer, color.r, color.g, color.b, color.a);
    for (int dy = -radius; dy <= radius; dy++) {
        int dx = (int)std::sqrt((double)(radius * radius - dy * dy));
        SDL_RenderDrawLine(renderer, centerX - dx, centerY + dy, centerX + dx, centerY + dy);
    }
}

void GUI::drawRing(int centerX, int centerY, int radius, int thickness, SDL_Color color) {
    SDL_SetRenderDrawColor(renderer, color.r, color.g, color.b, color.a);
    for (int t = 0; t < thickness; ++t) {
        int r = radius - t;
        for (int angle = 0; angle < 360; ++angle) {
            double rad = angle * M_PI / 180.0;
            int px = centerX + (int)(r * std::cos(rad));
            int py = centerY + (int)(r * std::sin(rad));
            SDL_RenderDrawPoint(renderer, px, py);
        }
    }
}

void GUI::drawRoundedRect(int x, int y, int w, int h, int r, SDL_Color color) {
    SDL_SetRenderDrawColor(renderer, color.r, color.g, color.b, color.a);
    SDL_Rect center = {x + r, y, w - 2 * r, h};
    SDL_RenderFillRect(renderer, &center);
    SDL_Rect left  = {x, y + r, r, h - 2 * r};
    SDL_RenderFillRect(renderer, &left);
    SDL_Rect right = {x + w - r, y + r, r, h - 2 * r};
    SDL_RenderFillRect(renderer, &right);
    auto fillCorner = [&](int cx, int cy) {
        for (int dy = -r; dy <= r; dy++) {
            int dx = (int)std::sqrt((double)(r * r - dy * dy));
            SDL_RenderDrawLine(renderer, cx - dx, cy + dy, cx + dx, cy + dy);
        }
    };
    fillCorner(x + r,     y + r);
    fillCorner(x + w - r - 1, y + r);
    fillCorner(x + r,     y + h - r - 1);
    fillCorner(x + w - r - 1, y + h - r - 1);
}

void GUI::drawRoundedRectOutline(int x, int y, int w, int h, int r, int thickness, SDL_Color color) {
    (void)r;
    SDL_SetRenderDrawColor(renderer, color.r, color.g, color.b, color.a);
    for (int t = 0; t < thickness; ++t) {
        SDL_Rect rect = {x + t, y + t, w - 2 * t, h - 2 * t};
        SDL_RenderDrawRect(renderer, &rect);
    }
}

void GUI::drawStone(int centerX, int centerY, int radius, Player player) {
    if (player == Player::BLACK) {
        // Soft drop shadow
        drawDisk(centerX + 2, centerY + 3, radius, SDL_Color{15, 10, 5, 130});
        // 3D polished black stone body with specular gradient
        for (int r = radius; r > 0; --r) {
            float pct = (float)(radius - r) / radius;
            int sx = (int)(4.0f * pct);
            int sy = (int)(4.0f * pct);
            Uint8 c = 18 + (Uint8)(55.0f * pct);
            drawDisk(centerX - sx, centerY - sy, r, SDL_Color{c, (Uint8)(c + 2), (Uint8)(c + 6), 255});
        }
        // Specular reflection highlight top-left
        drawDisk(centerX - 5, centerY - 5, 3, SDL_Color{255, 255, 255, 110});
        drawDisk(centerX - 4, centerY - 4, 1, SDL_Color{255, 255, 255, 180});
    } else if (player == Player::WHITE) {
        // Soft drop shadow
        drawDisk(centerX + 2, centerY + 3, radius, SDL_Color{15, 10, 5, 110});
        // 3D polished white stone body with specular gradient
        for (int r = radius; r > 0; --r) {
            float pct = (float)(radius - r) / radius;
            int sx = (int)(4.0f * pct);
            int sy = (int)(4.0f * pct);
            Uint8 c = 195 + (Uint8)(60.0f * pct);
            drawDisk(centerX - sx, centerY - sy, r, SDL_Color{c, (Uint8)std::min(255, c + 2), 255, 255});
        }
        // Specular reflection highlight top-left
        drawDisk(centerX - 5, centerY - 5, 3, SDL_Color{255, 255, 255, 210});
        drawDisk(centerX - 4, centerY - 4, 1, SDL_Color{255, 255, 255, 255});
    }
}

// ─── High-Definition Vector Font Engine ─────────────────────────────────────

void GUI::drawThickLine(int x1, int y1, int x2, int y2, int thickness, SDL_Color color) {
    SDL_SetRenderDrawColor(renderer, color.r, color.g, color.b, color.a);
    if (x1 == x2) {
        int half = thickness / 2;
        SDL_Rect rect = {x1 - half, std::min(y1, y2), thickness, std::abs(y2 - y1) + 1};
        SDL_RenderFillRect(renderer, &rect);
    } else if (y1 == y2) {
        int half = thickness / 2;
        SDL_Rect rect = {std::min(x1, x2), y1 - half, std::abs(x2 - x1) + 1, thickness};
        SDL_RenderFillRect(renderer, &rect);
    } else {
        for (int t = -thickness / 2; t <= thickness / 2; ++t) {
            SDL_RenderDrawLine(renderer, x1 + t, y1, x2 + t, y2);
            SDL_RenderDrawLine(renderer, x1, y1 + t, x2, y2 + t);
        }
    }
}

void GUI::drawVectorChar(char c, int x, int y, int scale, SDL_Color color) {
    int thickness = (scale <= 1) ? 1 : scale;
    int w = 4 * scale;
    int h = 7 * scale;

    auto L = [&](float x1, float y1, float x2, float y2) {
        int px1 = x + (int)(x1 * w);
        int py1 = y + (int)(y1 * h);
        int px2 = x + (int)(x2 * w);
        int py2 = y + (int)(y2 * h);
        drawThickLine(px1, py1, px2, py2, thickness, color);
    };

    switch (toupper(c)) {
        case '0': L(0,0,1,0); L(1,0,1,1); L(1,1,0,1); L(0,1,0,0); L(1,0,0,1); break;
        case '1': L(0.2f,0.2f,0.5f,0); L(0.5f,0,0.5f,1); L(0.1f,1,0.9f,1); break;
        case '2': L(0,0.2f,0.5f,0); L(0.5f,0,1,0.2f); L(1,0.2f,1,0.4f); L(1,0.4f,0,1); L(0,1,1,1); break;
        case '3': L(0,0,1,0); L(1,0,1,0.5f); L(0.3f,0.5f,1,0.5f); L(1,0.5f,1,1); L(1,1,0,1); break;
        case '4': L(0,0,0,0.5f); L(0,0.5f,1,0.5f); L(0.7f,0,0.7f,1); break;
        case '5': L(1,0,0,0); L(0,0,0,0.4f); L(0,0.4f,1,0.4f); L(1,0.4f,1,1); L(1,1,0,1); break;
        case '6': L(1,0,0,0); L(0,0,0,1); L(0,1,1,1); L(1,1,1,0.5f); L(1,0.5f,0,0.5f); break;
        case '7': L(0,0,1,0); L(1,0,0.3f,1); break;
        case '8': L(0,0,1,0); L(1,0,1,1); L(1,1,0,1); L(0,1,0,0); L(0,0.5f,1,0.5f); break;
        case '9': L(0,0.5f,0,0); L(0,0,1,0); L(1,0,1,1); L(1,1,0,1); L(1,0.5f,0,0.5f); break;
        case 'A': L(0,1,0.5f,0); L(0.5f,0,1,1); L(0.2f,0.6f,0.8f,0.6f); break;
        case 'B': L(0,0,0,1); L(0,0,0.8f,0); L(0.8f,0,0.8f,0.5f); L(0.8f,0.5f,0,0.5f); L(0,0.5f,0.9f,0.5f); L(0.9f,0.5f,0.9f,1); L(0.9f,1,0,1); break;
        case 'C': L(1,0.2f,0.3f,0); L(0.3f,0,0,0.3f); L(0,0.3f,0,0.7f); L(0,0.7f,0.3f,1); L(0.3f,1,1,0.8f); break;
        case 'D': L(0,0,0,1); L(0,0,0.6f,0); L(0.6f,0,1,0.4f); L(1,0.4f,1,0.6f); L(1,0.6f,0.6f,1); L(0.6f,1,0,1); break;
        case 'E': L(1,0,0,0); L(0,0,0,1); L(0,1,1,1); L(0,0.5f,0.7f,0.5f); break;
        case 'F': L(1,0,0,0); L(0,0,0,1); L(0,0.5f,0.7f,0.5f); break;
        case 'G': L(1,0.2f,0.3f,0); L(0.3f,0,0,0.3f); L(0,0.3f,0,0.7f); L(0,0.7f,0.3f,1); L(0.3f,1,1,1); L(1,1,1,0.5f); L(1,0.5f,0.5f,0.5f); break;
        case 'H': L(0,0,0,1); L(1,0,1,1); L(0,0.5f,1,0.5f); break;
        case 'I': L(0.2f,0,0.8f,0); L(0.5f,0,0.5f,1); L(0.2f,1,0.8f,1); break;
        case 'J': L(0.2f,0,0.8f,0); L(0.6f,0,0.6f,0.8f); L(0.6f,0.8f,0.3f,1); L(0.3f,1,0,0.7f); break;
        case 'K': L(0,0,0,1); L(1,0,0,0.5f); L(0,0.5f,1,1); break;
        case 'L': L(0,0,0,1); L(0,1,1,1); break;
        case 'M': L(0,1,0,0); L(0,0,0.5f,0.6f); L(0.5f,0.6f,1,0); L(1,0,1,1); break;
        case 'N': L(0,1,0,0); L(0,0,1,1); L(1,1,1,0); break;
        case 'O': L(0,0,1,0); L(1,0,1,1); L(1,1,0,1); L(0,1,0,0); break;
        case 'P': L(0,1,0,0); L(0,0,1,0); L(1,0,1,0.5f); L(1,0.5f,0,0.5f); break;
        case 'Q': L(0,0,1,0); L(1,0,1,0.8f); L(1,0.8f,0,0.8f); L(0,0.8f,0,0); L(0.5f,0.5f,1,1); break;
        case 'R': L(0,1,0,0); L(0,0,1,0); L(1,0,1,0.5f); L(1,0.5f,0,0.5f); L(0.3f,0.5f,1,1); break;
        case 'S': L(1,0.2f,0.3f,0); L(0.3f,0,0,0.3f); L(0,0.3f,0.8f,0.5f); L(0.8f,0.5f,1,0.7f); L(1,0.7f,0.7f,1); L(0.7f,1,0,0.8f); break;
        case 'T': L(0,0,1,0); L(0.5f,0,0.5f,1); break;
        case 'U': L(0,0,0,0.8f); L(0,0.8f,0.3f,1); L(0.3f,1,0.7f,1); L(0.7f,1,1,0.8f); L(1,0.8f,1,0); break;
        case 'V': L(0,0,0.5f,1); L(0.5f,1,1,0); break;
        case 'W': L(0,0,0.2f,1); L(0.2f,1,0.5f,0.4f); L(0.5f,0.4f,0.8f,1); L(0.8f,1,1,0); break;
        case 'X': L(0,0,1,1); L(1,0,0,1); break;
        case 'Y': L(0,0,0.5f,0.5f); L(1,0,0.5f,0.5f); L(0.5f,0.5f,0.5f,1); break;
        case 'Z': L(0,0,1,0); L(1,0,0,1); L(0,1,1,1); break;
        case ':': L(0.4f,0.2f,0.6f,0.2f); L(0.4f,0.8f,0.6f,0.8f); break;
        case '.': L(0.4f,0.9f,0.6f,0.9f); break;
        case '-': L(0.1f,0.5f,0.9f,0.5f); break;
        case '/': L(0.9f,0,0.1f,1); break;
        case '|': L(0.5f,0,0.5f,1); break;
        case '(': L(0.8f,0,0.2f,0.5f); L(0.2f,0.5f,0.8f,1); break;
        case ')': L(0.2f,0,0.8f,0.5f); L(0.8f,0.5f,0.2f,1); break;
        case '?': L(0,0.2f,0.5f,0); L(0.5f,0,1,0.2f); L(1,0.2f,0.5f,0.5f); L(0.5f,0.5f,0.5f,0.7f); L(0.4f,0.9f,0.6f,0.9f); break;
        case ' ': default: break;
    }
}

void GUI::drawText(const std::string& text, int x, int y, int scale, SDL_Color color) {
    int curX = x;
    int charW = 4 * scale;
    int spacing = 2 * scale;
    for (char c : text) {
        drawVectorChar(c, curX, y, scale, color);
        curX += charW + spacing;
    }
}

void GUI::drawTextCentered(const std::string& text, int cx, int y, int scale, SDL_Color color) {
    int charW = 4 * scale;
    int spacing = 2 * scale;
    int totalW = (int)text.length() * (charW + spacing) - spacing;
    drawText(text, cx - totalW / 2, y, scale, color);
}

void GUI::drawTextRight(const std::string& text, int rx, int y, int scale, SDL_Color color) {
    int charW = 4 * scale;
    int spacing = 2 * scale;
    int totalW = (int)text.length() * (charW + spacing) - spacing;
    drawText(text, rx - totalW, y, scale, color);
}
