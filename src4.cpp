#include <optional>
#include <string_view>

std::optional<int> readDigit(std::string_view input) {
    if (input.size() != 1 || input.front() < '1' || input.front() > '9') {
        return std::nullopt;
    }
    return input.front() - '0';
}
