from collections import Counter


# 1480 Running Sum of 1d Array
class RunningSum:
    def runningSum(self, nums: list[int]) -> list[int]:
        total = 0
        result = []
        for n in nums:
            total += n
            result.append(total)
        return result  # Time O(n), Space O(n)


# 1929 Concatenation of Array
class Concatenation:
    def getConcatenation(self, nums: list[int]) -> list[int]:
        return nums * 2  # Time O(n), Space O(n)


# 268 Missing Number
class MissingNumber:
    def missingNumber(self, nums: list[int]) -> int:
        n = len(nums)
        return n * (n + 1) // 2 - sum(nums)  # Time O(n), Space O(1)


# 217 Contains Duplicate
class ContainsDuplicate:
    def containsDuplicate(self, nums: list[int]) -> bool:
        return len(set(nums)) != len(nums)  # Time O(n), Space O(n)


# 242 Valid Anagram
class ValidAnagram:
    def isAnagram(self, s: str, t: str) -> bool:
        return Counter(s) == Counter(t)  # Time O(n), Space O(n)


# 1 Two Sum
class TwoSum:
    def twoSum(self, nums: list[int], target: int) -> list[int]:
        seen = {}
        for i, n in enumerate(nums):
            need = target - n
            if need in seen:
                return [seen[need], i]
            seen[n] = i
        # Time O(n) on average, Space O(n)
