#pragma once

#include <string>

class Player {
public:
    Player(int id);
    Player(const std::string& name);

    void attack();
    int getHealth() const;
    void setHealth(int h);
    std::string getName() const;
    void setName(const std::string& name);

    void debugLog();      // will be skipped
    void internalUpdate(); // will be skipped

    float speed;
};