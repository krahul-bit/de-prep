-- SQL 50 Joins, Wed Dec 16. ANSI JOINs only.

-- 577 Employee Bonus
select name, bonus from Employee left join bonus on
Employee.empId=bonus.empId where bonus.bonus<1000 OR bonus.bonus IS NULL;

-- 1280 Students and Examinations
select st.student_id,st.student_name,sb.subject_name,count(ex.student_id) as attended_exams
from Students st Cross join Subjects sb LEFT JOIN Examinations ex
ON st.student_id = ex.student_id AND sb.subject_name = ex.subject_name
group by st.student_id,st.student_name,sb.subject_name
order by st.student_id,sb.subject_name;

-- 570 Managers with at Least 5 Direct Reports
select a.name from Employee a INNER JOIN Employee b
 ON b.managerId=a.id group by a.id,a.name having count(*) >4;

-- 1934 Confirmation Rate
WITH confirmed AS (
    SELECT user_id, COUNT(*) AS c_count
    FROM Confirmations
    WHERE action = 'confirmed'
    GROUP BY user_id
),
total_c AS (
    SELECT user_id, COUNT(*) AS c_count
    FROM Confirmations
    GROUP BY user_id
)
SELECT
    a.user_id,
    ROUND(NVL(b.c_count / c.c_count, 0), 2) AS confirmation_rate
FROM Signups a
LEFT JOIN confirmed b ON a.user_id = b.user_id
LEFT JOIN total_c c ON a.user_id = c.user_id;
