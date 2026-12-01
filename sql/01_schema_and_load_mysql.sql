-- ============================================================================
-- 01_schema_and_load_mysql.sql
-- Purpose: Create normalized Star-Schema tables in MySQL 8.0+ for HR Analytics,
--          load processed CSV files, and expose an analytical master view.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS hr_workforce_analytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE hr_workforce_analytics;

-- Drop existing objects in reverse dependency order for clean re-runs
DROP VIEW IF EXISTS vw_hr_analytics_master;
DROP TABLE IF EXISTS fact_employee_survey;
DROP TABLE IF EXISTS dim_compensation;
DROP TABLE IF EXISTS dim_employees;
DROP TABLE IF EXISTS dim_department_role;

-- 1. Dimension: Department & Job Role
CREATE TABLE dim_department_role (
    RoleKey     INT          PRIMARY KEY,
    Department  VARCHAR(60)  NOT NULL,
    JobRole     VARCHAR(80)  NOT NULL,
    UNIQUE KEY uq_dept_role (Department, JobRole)
) ENGINE=InnoDB;

-- 2. Dimension: Employees (Demographics & Career Background)
CREATE TABLE dim_employees (
    EmployeeNumber       INT          PRIMARY KEY,
    Age                  TINYINT      NOT NULL,
    AgeGroup             VARCHAR(15)  NOT NULL,
    Gender               VARCHAR(15)  NOT NULL,
    MaritalStatus        VARCHAR(20)  NOT NULL,
    Education            TINYINT      NOT NULL,
    EducationLabel       VARCHAR(30)  NOT NULL,
    EducationField       VARCHAR(50)  NOT NULL,
    DistanceFromHome     SMALLINT     NOT NULL,
    DistanceBand         VARCHAR(25)  NOT NULL,
    BusinessTravel       VARCHAR(30)  NOT NULL,
    NumCompaniesWorked   TINYINT      NOT NULL,
    TotalWorkingYears    TINYINT      NOT NULL,
    RoleKey              INT          NOT NULL,
    JobLevel             TINYINT      NOT NULL,
    JobLevelLabel        VARCHAR(30)  NOT NULL,
    CONSTRAINT fk_emp_role FOREIGN KEY (RoleKey)
        REFERENCES dim_department_role(RoleKey),
    INDEX idx_emp_role (RoleKey),
    INDEX idx_emp_level (JobLevel)
) ENGINE=InnoDB;

-- 3. Dimension: Compensation & Overtime
CREATE TABLE dim_compensation (
    EmployeeNumber           INT            PRIMARY KEY,
    MonthlyIncome            INT            NOT NULL,
    AnnualIncome             INT            NOT NULL,
    IncomeBracket            VARCHAR(30)    NOT NULL,
    RoleMedianIncome         INT            NOT NULL,
    SalaryVsRoleMedianRatio  DECIMAL(6,3)   NOT NULL,
    DailyRate                INT            NOT NULL,
    HourlyRate               INT            NOT NULL,
    MonthlyRate              INT            NOT NULL,
    PercentSalaryHike        TINYINT        NOT NULL,
    StockOptionLevel         TINYINT        NOT NULL,
    OverTime                 VARCHAR(5)     NOT NULL,
    OverTimeFlag             TINYINT(1)     NOT NULL,
    CONSTRAINT fk_comp_emp FOREIGN KEY (EmployeeNumber)
        REFERENCES dim_employees(EmployeeNumber),
    INDEX idx_comp_overtime (OverTimeFlag),
    INDEX idx_comp_income (MonthlyIncome)
) ENGINE=InnoDB;

-- 4. Fact Table: Employee Tenure, Satisfaction, Performance & Attrition
CREATE TABLE fact_employee_survey (
    EmployeeNumber                INT           PRIMARY KEY,
    RoleKey                       INT           NOT NULL,
    Attrition                     VARCHAR(5)    NOT NULL,
    AttritionFlag                 TINYINT(1)    NOT NULL,
    YearsAtCompany                TINYINT       NOT NULL,
    TenureBand                    VARCHAR(20)   NOT NULL,
    YearsInCurrentRole            TINYINT       NOT NULL,
    YearsSinceLastPromotion       TINYINT       NOT NULL,
    YearsWithCurrManager          TINYINT       NOT NULL,
    PromotionStagnationRatio      DECIMAL(6,3)  NOT NULL,
    TrainingTimesLastYear         TINYINT       NOT NULL,
    EnvironmentSatisfaction       TINYINT       NOT NULL,
    EnvironmentSatisfactionLabel  VARCHAR(20)   NOT NULL,
    JobSatisfaction               TINYINT       NOT NULL,
    JobSatisfactionLabel          VARCHAR(20)   NOT NULL,
    RelationshipSatisfaction      TINYINT       NOT NULL,
    RelationshipSatisfactionLabel VARCHAR(20)   NOT NULL,
    WorkLifeBalance               TINYINT       NOT NULL,
    WorkLifeBalanceLabel          VARCHAR(20)   NOT NULL,
    JobInvolvement                TINYINT       NOT NULL,
    JobInvolvementLabel           VARCHAR(20)   NOT NULL,
    PerformanceRating             TINYINT       NOT NULL,
    PerformanceRatingLabel        VARCHAR(20)   NOT NULL,
    OverallSatisfactionScore      DECIMAL(4,2)  NOT NULL,
    AttritionRiskScore            SMALLINT      NOT NULL,
    RiskTier                      VARCHAR(20)   NOT NULL,
    CONSTRAINT fk_fact_emp FOREIGN KEY (EmployeeNumber)
        REFERENCES dim_employees(EmployeeNumber),
    CONSTRAINT fk_fact_role FOREIGN KEY (RoleKey)
        REFERENCES dim_department_role(RoleKey),
    INDEX idx_fact_attrition (AttritionFlag),
    INDEX idx_fact_tenure (YearsAtCompany),
    INDEX idx_fact_risk (RiskTier)
) ENGINE=InnoDB;

-- ============================================================================
-- DATA LOADING INSTRUCTIONS (MySQL 8.0+)
-- Enable local_infile if loading from client:
--   SET GLOBAL local_infile = 1;
--   mysql --local-infile=1 -u root -p hr_workforce_analytics
-- Replace <PROJECT_ROOT> with your absolute folder path (using forward slashes).
-- ============================================================================
/*
LOAD DATA LOCAL INFILE '<PROJECT_ROOT>/data/processed/dim_department_role.csv'
INTO TABLE dim_department_role
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE '<PROJECT_ROOT>/data/processed/dim_employees.csv'
INTO TABLE dim_employees
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE '<PROJECT_ROOT>/data/processed/dim_compensation.csv'
INTO TABLE dim_compensation
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE '<PROJECT_ROOT>/data/processed/fact_employee_survey.csv'
INTO TABLE fact_employee_survey
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;
*/

-- 5. Analytical Convenience View joining all 4 Star-Schema tables
CREATE VIEW vw_hr_analytics_master AS
SELECT
    e.EmployeeNumber,
    dr.Department,
    dr.JobRole,
    e.JobLevel,
    e.JobLevelLabel,
    e.Age,
    e.AgeGroup,
    e.Gender,
    e.MaritalStatus,
    e.Education,
    e.EducationLabel,
    e.EducationField,
    e.DistanceFromHome,
    e.DistanceBand,
    e.BusinessTravel,
    e.NumCompaniesWorked,
    e.TotalWorkingYears,
    c.MonthlyIncome,
    c.AnnualIncome,
    c.IncomeBracket,
    c.RoleMedianIncome,
    c.SalaryVsRoleMedianRatio,
    c.PercentSalaryHike,
    c.StockOptionLevel,
    c.OverTime,
    c.OverTimeFlag,
    f.Attrition,
    f.AttritionFlag,
    f.YearsAtCompany,
    f.TenureBand,
    f.YearsInCurrentRole,
    f.YearsSinceLastPromotion,
    f.YearsWithCurrManager,
    f.PromotionStagnationRatio,
    f.TrainingTimesLastYear,
    f.EnvironmentSatisfaction,
    f.EnvironmentSatisfactionLabel,
    f.JobSatisfaction,
    f.JobSatisfactionLabel,
    f.RelationshipSatisfaction,
    f.RelationshipSatisfactionLabel,
    f.WorkLifeBalance,
    f.WorkLifeBalanceLabel,
    f.JobInvolvement,
    f.JobInvolvementLabel,
    f.PerformanceRating,
    f.PerformanceRatingLabel,
    f.OverallSatisfactionScore,
    f.AttritionRiskScore,
    f.RiskTier
FROM fact_employee_survey AS f
INNER JOIN dim_employees AS e
    ON f.EmployeeNumber = e.EmployeeNumber
INNER JOIN dim_department_role AS dr
    ON f.RoleKey = dr.RoleKey
INNER JOIN dim_compensation AS c
    ON f.EmployeeNumber = c.EmployeeNumber;
