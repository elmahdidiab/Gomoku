#ifndef GUI_HPP
#define GUI_HPP

#include <SDL2/SDL.h>
#include <string>
#include <vector>
#include <thread>
#include <atomic>
#include <mutex>
#include "../core/Board.hpp"
#include "../core/AI.hpp"

class GUI {
public:
    GUI(Board& board);
    ~GUI();

    bool init();
    void run();

private:
    enum class GameMode {
        FRIEND,
        AI
    };

    Board& board;
    SDL_Window* window;
    SDL_Renderer* renderer;
    bool running;
    GameMode gameMode;

    // Track mode switch confirmation modal state
    bool showModeConfirmationModal;
    GameMode pendingGameMode;

    // AI Stats and Timer
    double lastAiTimeMs;
    int lastAiNodes;
    int lastAiDepth;

    // Move Suggestion / Hint feature
    bool showHint;
    int hintRow;
    int hintCol;

    // Track game state & match scores for UI
    int moveCount;
    int lastMoveRow;
    int lastMoveCol;
    Uint32 startTicks;
    std::vector<std::tuple<int, int>> moveHistory;
    int blackWins;
    int whiteWins;
    bool gameEndHandled;
    Player lastWinnerHandled;

    void updateWinState();

    // ── AI threading ──────────────────────────────────────────────
    std::thread            aiThread;
    std::atomic<bool>      aiRunning{false};   // true while AI is computing
    std::atomic<bool>      aiResultReady{false};
    std::atomic<uint32_t>  aiGen{0};
    std::mutex             aiMutex;
    AISearchResult         aiResult{-1, -1, 0, 0, 0.0, 4};

    // Hint threading
    std::thread            hintThread;
    std::atomic<bool>      hintRunning{false};
    std::atomic<bool>      hintResultReady{false};
    std::atomic<uint32_t>  hintGen{0};
    std::mutex             hintMutex;
    AISearchResult         hintResult{-1, -1, 0, 0, 0.0, 4};
    // ─────────────────────────────────────────────────────────────

    // Window dimensions
    static const int SIDEBAR_WIDTH = 340;
    static const int BOARD_AREA_SIZE = 800;
    static const int WINDOW_WIDTH = BOARD_AREA_SIZE + SIDEBAR_WIDTH;
    static const int WINDOW_HEIGHT = 800;
    static const int CELL_SIZE = 40;
    static const int BOARD_PADDING = 40;

    void handleEvents();
    void render();

    // Drawing helpers
    void drawBoard();
    void drawStones();
    void drawLastMoveMarker();
    void drawHintMarker();
    void drawCoordinateLabels();
    void drawSidebar();
    void drawConfirmationModal();
    void drawButton(const std::string& label, int x, int y, int w, int h,
                    SDL_Color baseColor, SDL_Color hoverColor, bool hovered, SDL_Color textColor = {240, 245, 255, 255});

    // Low-level graphics helpers
    void drawDisk(int centerX, int centerY, int radius, SDL_Color color);
    void drawRing(int centerX, int centerY, int radius, int thickness, SDL_Color color);
    void drawStone(int centerX, int centerY, int radius, Player player);
    void drawRoundedRect(int x, int y, int w, int h, int r, SDL_Color color);
    void drawRoundedRectOutline(int x, int y, int w, int h, int r, int thickness, SDL_Color color);

    // High-definition Vector Font Engine
    void drawThickLine(int x1, int y1, int x2, int y2, int thickness, SDL_Color color);
    void drawVectorChar(char c, int x, int y, int scale, SDL_Color color);
    void drawText(const std::string& text, int x, int y, int scale, SDL_Color color);
    void drawTextCentered(const std::string& text, int cx, int y, int scale, SDL_Color color);
    void drawTextRight(const std::string& text, int rx, int y, int scale, SDL_Color color);

    void launchAIThread(const Board& snapshot);
    void launchHintThread(const Board& snapshot);
    void applyPendingAIResult();
    void applyPendingHintResult();
    void performUndo();
};

#endif // GUI_HPP
