class Solution:
    def arrayChange(self, nums: list[int], operations: list[list[int]]) -> list[int]:
      
      for old , new in operations:
        for k in range(len(nums)):
              if(old == nums[k]):
                      nums[k] = new
                      break
               
          
      return nums
print(Solution().arrayChange([1, 2], [[1, 3], [2, 1], [3, 2]]))
class Solution:
    def arrayChange(self, nums: list[int], operations: list[list[int]]) -> list[int]:
      n = len(nums)
      m = len(operations)
      dict_nums = {index: value for index, value in enumerate(nums)}
      for old,new in operations:
              for k in range(n):
                  if(old == dict_nums[k]):
                      nums[k] = new
                      break
               
          
      return nums
print(Solution().arrayChange([1, 2], [[1, 3], [2, 1], [3, 2]]))


#cd "/d/Rossman Store Managment/backend"
#python -m uvicorn main:app --reload


#cd "/d/Rossman Store Managment/streamlit_app"
#python -m streamlit run app.py