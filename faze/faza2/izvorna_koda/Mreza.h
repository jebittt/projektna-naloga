#pragma once
#include <array>
#include <cstdint>
#include <filesystem>
#include <string>
#include <vector>

struct Tocka { double x, y; };
struct RobniPogoj {
    std::uint32_t id;
    std::string tip;
    double vrednost, h;
    std::vector<std::uint32_t> vozlisca;
};

class Mreza {
public:
    std::vector<Tocka> tocke;
    std::vector<std::array<std::uint32_t, 4>> celice;
    std::vector<RobniPogoj> robniPogoji;
    double dx = 0.0;
    static Mreza preberi(const std::filesystem::path& pot);
};

