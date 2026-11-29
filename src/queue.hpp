#pragma once
#include <array>
#include <atomic>
#include <cstddef>

// Single producer and single consumer. Each cursor has exactly one writer.
template<class T, std::size_t Capacity, std::size_t Reserve>
class Queue {
    static_assert(Reserve < Capacity);
    std::array<T, Capacity> slots{};
    alignas(64) std::atomic<std::size_t> head{0};
    alignas(64) std::atomic<std::size_t> tail{0};
public:
    bool push(const T &value, bool critical = false) {
        auto h = head.load(std::memory_order_relaxed);
        auto limit = critical ? Capacity : Capacity - Reserve;
        if (h - tail.load(std::memory_order_acquire) >= limit) return false;
        slots[h % Capacity] = value;
        head.store(h + 1, std::memory_order_release);
        return true;
    }
    bool pop(T &value) {
        auto t = tail.load(std::memory_order_relaxed);
        if (t == head.load(std::memory_order_acquire)) return false;
        value = slots[t % Capacity];
        tail.store(t + 1, std::memory_order_release);
        return true;
    }
};
