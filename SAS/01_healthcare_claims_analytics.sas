/* Set project directory */
%let project_path=/home/u64674552/healthcare_claims;

/* Import member information */
proc import datafile="&project_path./members.csv"
    out=work.members
    dbms=csv
    replace;
    guessingrows=max;
    getnames=yes;
run;

/* Import member enrollment */
proc import datafile="&project_path./member_enrollment.csv"
    out=work.enrollment
    dbms=csv
    replace;
    guessingrows=max;
    getnames=yes;
run;

/* Import claims */
proc import datafile="&project_path./claims.csv"
    out=work.claims
    dbms=csv
    replace;
    guessingrows=max;
    getnames=yes;
run;

/* Verify imported dataset structures and record counts */

proc contents data=work.members;
run;

proc contents data=work.enrollment;
run;

proc contents data=work.claims;
run;

/* Review sample records */

proc print data=work.members(obs=5);
run;

proc print data=work.enrollment(obs=5);
run;

proc print data=work.claims(obs=5);
run;

/* DATA QUALITY CHECKS */

/* 1. Check for duplicate claim IDs */
proc sql;
    create table duplicate_claims as
    select claim_id, count(*) as record_count
    from work.claims
    group by claim_id
    having count(*) > 1;
quit;

/* 2. Check for missing member IDs */
proc sql;
    create table missing_member_ids as
    select *
    from work.claims
    where missing(member_id);
quit;

/* 3. Identify claims without a matching member */
proc sql;
    create table unmatched_claims as
    select c.*
    from work.claims as c
    left join work.members as m
        on c.member_id = m.member_id
    where missing(m.member_id);
quit;

/* 4. Check invalid claim amounts */

proc sql;
    create table invalid_claim_amounts as
    select *
    from work.claims
    where missing(incurred_amount)
       or missing(paid_amount)
       or incurred_amount < 0
       or paid_amount < 0
       or paid_amount > incurred_amount;
quit;

/* 5. Check invalid member months */
proc sql;
    create table invalid_enrollment as
    select *
    from work.enrollment
    where missing(member_months)
       or member_months <= 0
       or member_months > 1;
quit;

/* 6. Check duplicate member-month records */
proc sql;
    create table duplicate_enrollment as
    select member_id, enrollment_month,
           count(*) as record_count
    from work.enrollment
    group by member_id, enrollment_month
    having count(*) > 1;
quit;

/* Summarize data quality exceptions */

proc sql;
    select "Duplicate claim IDs" as check_name,
           count(*) as exception_count
    from work.duplicate_claims

    union all

    select "Missing member IDs",
           count(*)
    from work.missing_member_ids

    union all

    select "Unmatched claims",
           count(*)
    from work.unmatched_claims

    union all

    select "Invalid claim amounts",
           count(*)
    from work.invalid_claim_amounts

    union all

    select "Invalid enrollment",
           count(*)
    from work.invalid_enrollment

    union all

    select "Duplicate enrollment",
           count(*)
    from work.duplicate_enrollment;
quit;

/* ENRICH CLAIMS WITH MEMBER INFORMATION */

proc sql;
    create table work.claims_enriched as
    select
        c.*,
        m.line_of_business,
        m.state
    from work.claims as c
    left join work.members as m
        on c.member_id = m.member_id;
quit;


/* SUMMARIZE CLAIM EXPERIENCE BY LINE OF BUSINESS */

proc sql;
    create table work.claim_summary as
    select
        line_of_business,
        count(*) as claim_count,
        sum(incurred_amount) as total_incurred format=dollar18.2,
        sum(paid_amount) as total_paid format=dollar18.2,
        mean(incurred_amount) as average_claim_severity format=dollar12.2
    from work.claims_enriched
    group by line_of_business;
quit;


/* CALCULATE MEMBER MONTHS BY LINE OF BUSINESS */

proc sql;
    create table work.enrollment_summary as
    select
        m.line_of_business,
        sum(e.member_months) as total_member_months
    from work.enrollment as e
    inner join work.members as m
        on e.member_id = m.member_id
    group by m.line_of_business;
quit;


/* CALCULATE ACTUARIAL PRICING METRICS */

proc sql;
    create table work.lob_actuarial_summary as
    select
        c.line_of_business,
        c.claim_count,
        c.total_incurred,
        c.total_paid,
        c.average_claim_severity,
        e.total_member_months,
        c.total_incurred / e.total_member_months
            as incurred_pmpm format=dollar12.2,
        c.claim_count / e.total_member_months * 1000
            as claims_per_1000 format=comma12.2
    from work.claim_summary as c
    inner join work.enrollment_summary as e
        on c.line_of_business = e.line_of_business;
quit;


/* DISPLAY FINAL ACTUARIAL SUMMARY */

proc print data=work.lob_actuarial_summary noobs;
    title "Healthcare Claims Experience by Line of Business";
run;


/* MONTHLY INCURRED CLAIMS EXPERIENCE */

/* Step 1: Aggregate enrollment independently */

proc sql;
    create table work.monthly_enrollment as
    select
        m.line_of_business,
        intnx('month', e.enrollment_month, 0, 'b')
            as service_month format=monyy7.,
        sum(e.member_months) as total_member_months
    from work.enrollment as e
    inner join work.members as m
        on e.member_id = m.member_id
    group by
        m.line_of_business,
        calculated service_month;
quit;


/* Step 2: Aggregate incurred claims independently */

proc sql;
    create table work.monthly_claims as
    select
        m.line_of_business,
        intnx('month', c.service_date, 0, 'b')
            as service_month format=monyy7.,
        sum(c.incurred_amount) as total_incurred
            format=dollar18.2
    from work.claims as c
    inner join work.members as m
        on c.member_id = m.member_id
    group by
        m.line_of_business,
        calculated service_month;
quit;


/* Step 3: Combine monthly claims and enrollment */

proc sql;
    create table work.monthly_experience as
    select
        e.line_of_business,
        e.service_month,
        coalesce(c.total_incurred, 0)
            as total_incurred format=dollar18.2,
        e.total_member_months,
        calculated total_incurred /
            e.total_member_months
            as incurred_pmpm format=dollar12.2
    from work.monthly_enrollment as e
    left join work.monthly_claims as c
        on e.line_of_business = c.line_of_business
        and e.service_month = c.service_month
    order by
        e.line_of_business,
        e.service_month;
quit;


/* Step 4: Display monthly actuarial experience */

proc print data=work.monthly_experience noobs;
    title "Monthly Incurred Claims Experience by Line of Business";
run;


/* CLAIM STATUS DISTRIBUTION */

proc freq data=work.claims;
    tables claim_status;
    title "Claim Status Distribution";
run;


/* SERVICE CATEGORY DISTRIBUTION */

proc freq data=work.claims;
    tables service_category;
    title "Claims Distribution by Service Category";
run;


/* DESCRIPTIVE CLAIM STATISTICS */

proc means data=work.claims
    n mean std min max sum maxdec=2;
    var incurred_amount paid_amount;
    title "Descriptive Statistics for Incurred and Paid Claims";
run;


/* CLAIM COST STATISTICS BY SERVICE CATEGORY */

proc means data=work.claims
    n mean sum maxdec=2;
    class service_category;
    var incurred_amount paid_amount;
    title "Claim Cost Statistics by Service Category";
run;


/* MONTHLY INCURRED PMPM TREND BY LINE OF BUSINESS */

/* Save chart as PNG */

ods listing gpath="&project_path.";

ods graphics / reset
    imagename="SAS_Monthly_Incurred_PMPM"
    imagefmt=png
    width=10in
    height=6in;

/* Generate chart */

proc sgplot data=work.monthly_experience;
    series x=service_month y=incurred_pmpm /
        group=line_of_business
        markers
        lineattrs=(thickness=2);

    xaxis label="Service Month"
        interval=month
        fitpolicy=rotate;

    yaxis label="Incurred PMPM ($)"
        min=5400
        max=7200
        values=(5400 to 7200 by 200)
        grid;

    title "Monthly Incurred PMPM Trends by Line of Business";
run;

ods graphics / reset;
ods listing close;


/* DERIVE UNPAID CLAIM AMOUNT USING DATA STEP */

data work.claims_valuation;
    set work.claims;

    unpaid_amount = incurred_amount - paid_amount;

    format unpaid_amount dollar12.2;
run;


/* REVIEW DERIVED CLAIM VALUATION DATA */

proc print data=work.claims_valuation(obs=10) noobs;
    var claim_id
        member_id
        incurred_amount
        paid_amount
        unpaid_amount
        claim_status;

    title "Claim-Level Unpaid Amount Analysis";
run;


/* AGGREGATE UNPAID CLAIMS BY LOB AND CLAIM STATUS */

proc sql;
    create table work.unpaid_claims_summary as
    select
        m.line_of_business,
        c.claim_status,
        count(*) as claim_count,
        sum(c.incurred_amount) as total_incurred
            format=dollar18.2,
        sum(c.paid_amount) as total_paid
            format=dollar18.2,
        sum(c.unpaid_amount) as total_unpaid
            format=dollar18.2
    from work.claims_valuation as c
    inner join work.members as m
        on c.member_id = m.member_id
    group by
        m.line_of_business,
        c.claim_status
    order by
        m.line_of_business,
        c.claim_status;
quit;


/* DISPLAY UNPAID CLAIMS SUMMARY */

proc print data=work.unpaid_claims_summary noobs;
    title "Unpaid Claims Summary by Line of Business and Claim Status";
run;

/* UNPAID CLAIMS AS A PERCENTAGE OF INCURRED CLAIMS */

proc sql;
    create table work.lob_unpaid_summary as
    select
        m.line_of_business,
        count(*) as claim_count,
        sum(c.incurred_amount) as total_incurred
            format=dollar18.2,
        sum(c.paid_amount) as total_paid
            format=dollar18.2,
        sum(c.unpaid_amount) as total_unpaid
            format=dollar18.2,
        calculated total_unpaid /
            calculated total_incurred
            as unpaid_percentage format=percent8.2
    from work.claims_valuation as c
    inner join work.members as m
        on c.member_id = m.member_id
    group by m.line_of_business
    order by m.line_of_business;
quit;

proc print data=work.lob_unpaid_summary noobs;
    title "Unpaid Claims as a Percentage of Incurred Claims by LOB";
run;

/* PAID-TO-INCURRED RATIO BY LINE OF BUSINESS */

proc sql;
    create table work.lob_paid_ratio as
    select
        m.line_of_business,
        sum(c.paid_amount) as total_paid
            format=dollar18.2,
        sum(c.incurred_amount) as total_incurred
            format=dollar18.2,
        calculated total_paid /
            calculated total_incurred
            as paid_to_incurred_ratio format=percent8.2
    from work.claims_valuation as c
    inner join work.members as m
        on c.member_id = m.member_id
    group by m.line_of_business
    order by m.line_of_business;
quit;

proc print data=work.lob_paid_ratio noobs;
    title "Paid-to-Incurred Ratio by Line of Business";
run;

/* CLAIMS EXPERIENCE BY SERVICE CATEGORY AND LINE OF BUSINESS */

proc sql;
    create table work.service_lob_summary as
    select
        m.line_of_business,
        c.service_category,
        count(*) as claim_count,
        sum(c.incurred_amount) as total_incurred
            format=dollar18.2,
        mean(c.incurred_amount) as average_severity
            format=dollar12.2
    from work.claims_valuation as c
    inner join work.members as m
        on c.member_id = m.member_id
    group by
        m.line_of_business,
        c.service_category
    order by
        m.line_of_business,
        c.service_category;
quit;

proc print data=work.service_lob_summary noobs;
    title "Claims Experience by Service Category and Line of Business";
run;

/* TOTAL INCURRED CLAIMS BY LINE OF BUSINESS */

proc sql;
    create table work.lob_incurred_totals as
    select
        m.line_of_business,
        sum(c.incurred_amount) as total_lob_incurred
            format=dollar18.2
    from work.claims_valuation as c
    inner join work.members as m
        on c.member_id = m.member_id
    group by m.line_of_business;
quit;


/* SERVICE CATEGORY SHARE OF TOTAL INCURRED CLAIMS */

proc sql;
    create table work.service_lob_distribution as
    select
        s.line_of_business,
        s.service_category,
        s.claim_count,
        s.total_incurred,
        t.total_lob_incurred,
        s.total_incurred / t.total_lob_incurred
            as incurred_cost_percentage format=percent8.2
    from work.service_lob_summary as s
    inner join work.lob_incurred_totals as t
        on s.line_of_business = t.line_of_business
    order by s.line_of_business, s.service_category;
quit;

proc print data=work.service_lob_distribution noobs;
    title "Percentage of Incurred Claims by Service Category and LOB";
run;

/* MEMBER MONTHS BY LINE OF BUSINESS */

proc sql;
    create table work.lob_member_months as
    select
        m.line_of_business,
        sum(e.member_months) as total_member_months
    from work.enrollment as e
    inner join work.members as m
        on e.member_id = m.member_id
    group by m.line_of_business;
quit;


/* INCURRED CLAIMS BY SERVICE CATEGORY AND LOB */

proc sql;
    create table work.service_category_claims as
    select
        m.line_of_business,
        c.service_category,
        sum(c.incurred_amount) as total_incurred
            format=dollar18.2
    from work.claims_valuation as c
    inner join work.members as m
        on c.member_id = m.member_id
    group by
        m.line_of_business,
        c.service_category;
quit;


/* INCURRED PMPM BY SERVICE CATEGORY */

proc sql;
    create table work.service_category_pmpm as
    select
        c.line_of_business,
        c.service_category,
        c.total_incurred,
        e.total_member_months,
        c.total_incurred / e.total_member_months
            as incurred_pmpm format=dollar12.2
    from work.service_category_claims as c
    inner join work.lob_member_months as e
        on c.line_of_business = e.line_of_business
    order by
        c.line_of_business,
        c.service_category;
quit;

proc print data=work.service_category_pmpm noobs;
    title "Incurred PMPM by Service Category and Line of Business";
run;

/* CLAIM COUNTS BY SERVICE CATEGORY AND LOB */

proc sql;
    create table work.service_category_utilization as
    select
        m.line_of_business,
        c.service_category,
        count(*) as claim_count
    from work.claims as c
    inner join work.members as m
        on c.member_id = m.member_id
    group by
        m.line_of_business,
        c.service_category;
quit;

/* UTILIZATION PER 1,000 MEMBER MONTHS */

proc sql;
    create table work.svc_util_rate as
    select
        c.line_of_business,
        c.service_category,
        c.claim_count,
        e.total_member_months,
        (c.claim_count / e.total_member_months) * 1000
            as claims_per_1000_member_months format=comma12.2
    from work.service_category_utilization as c
    inner join work.lob_member_months as e
        on c.line_of_business = e.line_of_business
    order by
        c.line_of_business,
        c.service_category;
quit;

proc print data=work.svc_util_rate noobs;
    title "Claims Utilization per 1,000 Member Months by Service Category and LOB";
run;

/* RECONCILE SERVICE CATEGORY PMPM TO TOTAL LOB PMPM */

proc sql;
    create table work.lob_pmpm_reconciliation as
    select
        s.line_of_business,
        sum(s.total_incurred) as service_category_incurred
            format=dollar18.2,
        max(s.total_member_months) as total_member_months,
        sum(s.total_incurred) / max(s.total_member_months)
            as service_category_pmpm format=dollar12.2,
        a.incurred_pmpm as total_lob_pmpm format=dollar12.2,
        (sum(s.total_incurred) / max(s.total_member_months))
            - a.incurred_pmpm
            as pmpm_difference format=dollar12.2
    from work.service_category_pmpm as s
    inner join work.lob_actuarial_summary as a
        on s.line_of_business = a.line_of_business
    group by
        s.line_of_business,
        a.incurred_pmpm
    order by
        s.line_of_business;
quit;

proc print data=work.lob_pmpm_reconciliation noobs;
    title "Service Category PMPM Reconciliation by Line of Business";
run;

/* REVIEW CLAIMS DATASET VARIABLES
   Identify available dates and fields needed to construct
   a paid claims development triangle and estimate IBNR. */
proc contents data=work.claims varnum;
    title "Claims Dataset Variable Review";
run;

/* REVIEW CLAIM PAYMENT LAGS
   Evaluate the time between service dates and payment dates
   before constructing a paid claims development triangle. */

proc sql;
    create table work.payment_lag_review as
    select
        claim_status,
        count(*) as claim_count,
        sum(missing(paid_date)) as missing_paid_dates,
        min(service_date) as earliest_service_date format=date9.,
        max(service_date) as latest_service_date format=date9.,
        min(paid_date) as earliest_paid_date format=date9.,
        max(paid_date) as latest_paid_date format=date9.,
        mean(intck('month', service_date, paid_date))
            as average_payment_lag_months format=8.2
    from work.claims
    group by claim_status
    order by claim_status;
quit;

proc print data=work.payment_lag_review noobs;
    title "Claims Payment Lag Review by Claim Status";
run;

/* PAID CLAIMS DEVELOPMENT ANALYSIS
   Calculate development months between service and payment dates.
   Exclude pending claims because they have no payment dates. */

data work.paid_claims_development;
    set work.claims;

    where claim_status = "Paid"
      and not missing(paid_date);

    service_month = intnx('month', service_date, 0, 'b');

    development_month =
        intck('month', service_date, paid_date);

    format service_month monyy7.;
run;

proc print data=work.paid_claims_development(obs=15) noobs;
    var claim_id
        service_date
        paid_date
        service_month
        development_month
        paid_amount;

    title "Paid Claims Development Period Review";
run;

/* INCREMENTAL PAID CLAIMS DEVELOPMENT TRIANGLE
   Aggregate paid amounts by service month and development month. */

proc sql;
    create table work.paid_development_triangle as
    select
        service_month,
        development_month,
        sum(paid_amount) as incremental_paid format=dollar14.2,
        count(*) as claim_count
    from work.paid_claims_development
    group by service_month, development_month
    order by service_month, development_month;
quit;

proc print data=work.paid_development_triangle noobs;
    title "Incremental Paid Claims Development Triangle";
run;

/* CUMULATIVE PAID CLAIMS DEVELOPMENT
   Calculate cumulative paid amounts by service month. */

proc sort data=work.paid_development_triangle
          out=work.paid_development_sorted;
    by service_month development_month;
run;

data work.paid_development_cumulative;
    set work.paid_development_sorted;
    by service_month;

    retain cumulative_paid;

    if first.service_month then cumulative_paid = 0;

    cumulative_paid + incremental_paid;

    format cumulative_paid dollar14.2;
run;

proc print data=work.paid_development_cumulative noobs;
    var service_month
        development_month
        incremental_paid
        cumulative_paid;

    title "Cumulative Paid Claims Development";
run;

/* PAID CLAIMS AGE-TO-AGE DEVELOPMENT FACTORS */

proc sort data=work.paid_development_cumulative
          out=work.paid_cumulative_sorted;
    by service_month development_month;
run;

data work.paid_development_factors;
    set work.paid_cumulative_sorted;
    by service_month;

    retain previous_cumulative;

    if first.service_month then previous_cumulative = .;

    if not first.service_month and previous_cumulative > 0 then
        age_to_age_factor = cumulative_paid / previous_cumulative;
    else
        age_to_age_factor = .;

    previous_cumulative = cumulative_paid;

    format age_to_age_factor 8.4;
run;

proc print data=work.paid_development_factors noobs;
    var service_month
        development_month
        cumulative_paid
        age_to_age_factor;

    title "Paid Claims Age-to-Age Development Factors";
run;

/* VOLUME-WEIGHTED PAID CLAIMS DEVELOPMENT FACTORS */

proc sql;
    create table work.paid_weighted_factors as
    select
        a.development_month,
        sum(b.cumulative_paid) /
        sum(a.cumulative_paid) as weighted_factor
            format=16.10
    from work.paid_development_cumulative as a
    inner join work.paid_development_cumulative as b
        on a.service_month = b.service_month
       and b.development_month = a.development_month + 1
    group by a.development_month
    order by a.development_month;
quit;

proc print data=work.paid_weighted_factors noobs;
    title "Volume-Weighted Paid Claims Development Factors";
run;

/* CUMULATIVE PAID CLAIMS DEVELOPMENT FACTORS */

proc sort data=work.paid_weighted_factors
          out=work.paid_weighted_factors_sorted;
    by descending development_month;
run;

data work.paid_cumulative_factors;
    set work.paid_weighted_factors_sorted;

    retain cumulative_development_factor 1;

    cumulative_development_factor =
        cumulative_development_factor * weighted_factor;

    format cumulative_development_factor 16.10;
run;

proc sort data=work.paid_cumulative_factors;
    by development_month;
run;

proc print data=work.paid_cumulative_factors noobs;
    var development_month
        weighted_factor
        cumulative_development_factor;

    title "Cumulative Paid Claims Development Factors";
run;

/*==============================================================*/
/*  PAID CLAIMS DEVELOPMENT - ACTUARIAL INTERPRETATION          */
/*==============================================================*/

/*
1. Paid claims development factors measure how cumulative paid
   claims increase as claims mature over successive development
   periods.

2. The volume-weighted age-to-age factors range from 7.4004
   at development month 0 to 1.0869 at development month 5.

3. The cumulative development factor at development month 0
   is approximately 39.0022, based on the synthetic dataset.

4. These factors illustrate the mechanics of paid claims
   development and are not validated estimates of ultimate
   claims liabilities.

5. The dataset contains simplified payment patterns and does
   not independently identify incurred-but-not-reported (IBNR)
   claims because claim reporting dates are unavailable.
*/

proc print data=work.lob_actuarial_summary noobs;
run;

proc print data=work.unpaid_claims_summary noobs;
run;

/*==============================================================*/
/* FINAL CHECK: INCURRED = PAID + UNPAID BY LINE OF BUSINESS    */
/*==============================================================*/

proc sql;
    create table work.lob_financial_reconciliation as
    select
        a.line_of_business,
        a.total_incurred,
        a.total_paid,
        sum(b.total_unpaid) as total_unpaid,
        a.total_incurred -
            (a.total_paid + calculated total_unpaid)
            as reconciliation_difference
                format=dollar14.2
    from work.lob_actuarial_summary as a
    inner join work.unpaid_claims_summary as b
        on a.line_of_business = b.line_of_business
    group by
        a.line_of_business,
        a.total_incurred,
        a.total_paid;
quit;

proc print data=work.lob_financial_reconciliation noobs;
    title "Final LOB Financial Reconciliation";
run;
