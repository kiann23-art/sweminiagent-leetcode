from typing import List

class Solution:
    def finalPositionOfSnake(self, n: int, commands: List[str]) -> int:
        r, c = 0, 0
        for cmd in commands:
            if cmd == "UP":
                r -= 1
            elif cmd == "DOWN":
                r += 1
            elif cmd == "LEFT":
                c -= 1
            elif cmd == "RIGHT":
                c += 1
        return (r * n) + c

if __name__ == "__main__":
    sol = Solution()
    print(sol.finalPositionOfSnake(2, ["RIGHT", "DOWN"])) # Output: 3
    print(sol.finalPositionOfSnake(3, ["DOWN", "RIGHT", "UP"])) # Output: 1
