# Healthcare Claims Analytics - R Project
# Step 1: Import synthetic healthcare claims data

# Load packages
library(readr)
library(dplyr)
library(tidyr)
library(ggplot2)
library(lubridate)
library(moments)

# Set project directory
project_path <- "C:/Users/varun/Documents/healthcare-claims-analytics"

# Import datasets
members <- read_csv(file.path(project_path, "data", "members.csv"))

enrollment <- read_csv(file.path(project_path, "data", "member_enrollment.csv"))

claims <- read_csv(file.path(project_path, "data", "claims.csv"))

# Display dataset dimensions
dim(members)
dim(enrollment)
dim(claims)

# Display first few rows
head(members)
head(enrollment)
head(claims)

# Step 2: Validate imported data

# Check missing values
colSums(is.na(members))
colSums(is.na(enrollment))
colSums(is.na(claims))

# Check duplicate records
sum(duplicated(members$member_id))
sum(duplicated(claims$claim_id))

# Check unmatched member records
sum(!claims$member_id %in% members$member_id)
sum(!enrollment$member_id %in% members$member_id)

# Check invalid claim amounts
sum(claims$incurred_amount < 0, na.rm = TRUE)
sum(claims$paid_amount < 0, na.rm = TRUE)

# Check invalid enrollment exposure
sum(enrollment$member_months <= 0, na.rm = TRUE)
sum(enrollment$member_months > 1, na.rm = TRUE)

# Check missing service dates
sum(is.na(claims$service_date))

# Check paid dates occurring before service dates
sum(
  !is.na(claims$paid_date) &
    claims$paid_date < claims$service_date
)

# Check claim status
table(claims$claim_status)

# Check lines of business
table(members$line_of_business)

# Check service categories
table(claims$service_category)


# Step 3: Prepare data for actuarial analysis

# Convert enrollment month into a date
enrollment <- enrollment %>%
  mutate(
    enrollment_month = as.Date(paste0(enrollment_month, "-01"))
  )

# Add line of business to claims
claims <- claims %>%
  left_join(
    members %>% select(member_id, line_of_business, state),
    by = "member_id"
  )

# Check for unmatched claims after joining member information
sum(is.na(claims$line_of_business))
sum(is.na(claims$state))

# Check resulting data
dim(claims)
head(claims)


# Step 4: Claims frequency, severity, and PMPM analysis

# Calculate member months by line of business
member_months_by_lob <- enrollment %>%
  left_join(
    members %>% select(member_id, line_of_business),
    by = "member_id"
  ) %>%
  group_by(line_of_business) %>%
  summarise(
    member_months = sum(member_months),
    .groups = "drop"
  )

# Calculate claims experience by line of business
claims_by_lob <- claims %>%
  group_by(line_of_business) %>%
  summarise(
    claim_count = n(),
    incurred_claims = sum(incurred_amount),
    average_claim_severity = mean(incurred_amount),
    .groups = "drop"
  )

# Combine claims and enrollment data
actuarial_summary <- claims_by_lob %>%
  left_join(member_months_by_lob, by = "line_of_business") %>%
  mutate(
    claims_frequency_per_1000 = 
      claim_count / member_months * 1000,
    claims_pmpm = incurred_claims / member_months
  )

# Display actuarial results
print(actuarial_summary)


# Step 5: Claims analysis by service category and line of business

service_category_summary <- claims %>%
  group_by(line_of_business, service_category) %>%
  summarise(
    claim_count = n(),
    incurred_claims = sum(incurred_amount),
    average_claim_severity = mean(incurred_amount),
    .groups = "drop"
  ) %>%
  group_by(line_of_business) %>%
  mutate(
    percentage_of_incurred_claims =
      incurred_claims / sum(incurred_claims) * 100
  ) %>%
  ungroup()

print(service_category_summary)


# Step 6: Calculate incurred PMPM by service category and line of business

service_category_pmpm <- service_category_summary %>%
  left_join(
    member_months_by_lob,
    by = "line_of_business"
  ) %>%
  mutate(
    incurred_pmpm = incurred_claims / member_months
  ) %>%
  select(
    line_of_business,
    service_category,
    incurred_claims,
    member_months,
    incurred_pmpm,
    percentage_of_incurred_claims
  )

print(service_category_pmpm)


# Step 7: Analyze monthly incurred claims and PMPM

# Calculate member months by line of business and month
monthly_member_months <- enrollment %>%
  left_join(
    members %>% select(member_id, line_of_business),
    by = "member_id"
  ) %>%
  group_by(
    line_of_business,
    service_month = enrollment_month
  ) %>%
  summarise(
    member_months = sum(member_months),
    .groups = "drop"
  )

# Calculate incurred claims by line of business and month
monthly_claims <- claims %>%
  mutate(
    service_month = floor_date(service_date, unit = "month")
  ) %>%
  group_by(line_of_business, service_month) %>%
  summarise(
    claim_count = n(),
    incurred_claims = sum(incurred_amount),
    .groups = "drop"
  )

# Combine claims and member-month exposure
monthly_claims_summary <- monthly_member_months %>%
  left_join(
    monthly_claims,
    by = c("line_of_business", "service_month")
  ) %>%
  mutate(
    claim_count = coalesce(claim_count, 0L),
    incurred_claims = coalesce(incurred_claims, 0),
    incurred_pmpm = incurred_claims / member_months
  )

# Display results
print(monthly_claims_summary)


# Step 8: Visualize monthly incurred PMPM by line of business

monthly_pmpm_plot <- ggplot(
  monthly_claims_summary,
  aes(
    x = service_month,
    y = incurred_pmpm,
    color = line_of_business,
    group = line_of_business
  )
) +
  geom_line(linewidth = 1) +
  geom_point(size = 2) +
  scale_x_date(
    date_breaks = "1 month",
    date_labels = "%b %Y"
  ) +
  scale_y_continuous(
    breaks = seq(5000, 7000, by = 200),
    labels = scales::label_dollar()
  ) +
  labs(
    title = "Monthly Incurred Claims PMPM by Line of Business",
    x = "Service Month",
    y = "Incurred Claims PMPM ($)",
    color = "Line of Business"
  ) +
  theme_minimal() +
  theme(
    axis.text.x = element_text(
      angle = 45,
      hjust = 1
    )
  )

# Display graph
print(monthly_pmpm_plot)

# Save graph to project outputs folder
ggsave(
  filename = file.path(
    project_path,
    "outputs",
    "r_monthly_incurred_pmpm.png"
  ),
  plot = monthly_pmpm_plot,
  width = 11,
  height = 6,
  dpi = 300
)


# Step 9: Visualize service category PMPM by line of business

service_category_pmpm_plot <- ggplot(
  service_category_pmpm,
  aes(
    x = service_category,
    y = incurred_pmpm,
    fill = line_of_business
  )
) +
  geom_col(
    position = position_dodge(width = 0.9),
    width = 0.8
  ) +
  geom_text(
    aes(label = scales::dollar(round(incurred_pmpm, 0))),
    position = position_dodge(width = 0.9),
    vjust = -0.4,
    size = 3
  ) +
  scale_y_continuous(
    breaks = seq(0, 2000, by = 200),
    labels = scales::label_dollar(),
    expand = expansion(mult = c(0, 0.12))
  ) +
  labs(
    title = "Incurred Claims PMPM by Service Category and Line of Business",
    x = "Service Category",
    y = "Incurred Claims PMPM ($)",
    fill = "Line of Business"
  ) +
  theme_minimal()

# Display graph
print(service_category_pmpm_plot)

# Save graph
ggsave(
  filename = file.path(
    project_path,
    "outputs",
    "r_service_category_pmpm.png"
  ),
  plot = service_category_pmpm_plot,
  width = 12,
  height = 7,
  dpi = 300
)


# Step 10A: Prepare member-level claims frequency data

# Calculate member-month exposure by member
member_exposure <- enrollment %>%
  group_by(member_id) %>%
  summarise(
    member_months = sum(member_months),
    .groups = "drop"
  )

# Calculate claim count by member
member_claim_counts <- claims %>%
  group_by(member_id) %>%
  summarise(
    claim_count = n(),
    .groups = "drop"
  )

# Combine member information, exposure, and claim counts
frequency_data <- members %>%
  left_join(member_exposure, by = "member_id") %>%
  left_join(member_claim_counts, by = "member_id") %>%
  mutate(
    claim_count = coalesce(claim_count, 0),
    line_of_business = as.factor(line_of_business),
    state = as.factor(state)
  )

# Display results
dim(frequency_data)
head(frequency_data)
summary(frequency_data)


# Step 10B: Fit Poisson regression model for claims frequency

frequency_model <- glm(
  claim_count ~ line_of_business + state +
    offset(log(member_months)),
  family = poisson(link = "log"),
  data = frequency_data
)

# Display model results
summary(frequency_model)


# Step 10C: Check Poisson model for overdispersion

# Calculate Pearson chi-square dispersion statistic
pearson_dispersion <- sum(
  residuals(frequency_model, type = "pearson")^2
) / df.residual(frequency_model)

# Calculate residual deviance divided by degrees of freedom
deviance_dispersion <- deviance(frequency_model) /
  df.residual(frequency_model)

# Display diagnostic results
cat("Pearson Dispersion:", pearson_dispersion, "\n")
cat("Deviance Dispersion:", deviance_dispersion, "\n")

# Interpretation:
# The Pearson dispersion statistic is approximately 1.00.
# The deviance dispersion statistic is also approximately 1.00.
# These results indicate no meaningful evidence of overdispersion.
# The Poisson model's variance assumption appears reasonable
# for this dataset.


# Step 10D: Calculate frequency rate ratios

frequency_rate_ratios <- exp(
  coef(frequency_model)
)

# Calculate percentage differences
frequency_percentage_differences <- (
  frequency_rate_ratios - 1
) * 100

# Combine results into a summary table
frequency_model_results <- data.frame(
  model_variable = names(frequency_rate_ratios),
  rate_ratio = as.numeric(frequency_rate_ratios),
  percentage_difference = as.numeric(
    frequency_percentage_differences
  )
)

# Display results
print(frequency_model_results, row.names = FALSE)


# Step 11A: Check incurred claim amounts

summary(claims$incurred_amount)

sum(claims$incurred_amount <= 0)


# Step 11B: Examine claim severity distribution

# Summary statistics
cat("Claim Severity Summary:\n")
print(summary(claims$incurred_amount))

# Calculate mean and median
claim_mean <- mean(claims$incurred_amount)
claim_median <- median(claims$incurred_amount)

cat("\nMean:", claim_mean, "\n")
cat("Median:", claim_median, "\n")

# Calculate standard deviation
claim_sd <- sd(claims$incurred_amount)

cat("Standard Deviation:", claim_sd, "\n")

# Calculate skewness
claim_skewness <- skewness(claims$incurred_amount)

cat("Skewness:", claim_skewness, "\n")

# Calculate number of nonpositive claim amounts
nonpositive_claims <- sum(claims$incurred_amount <= 0)

cat("Nonpositive Claim Amounts:", nonpositive_claims, "\n")

# Visualize claim severity distribution
severity_distribution_plot <- ggplot(
  claims,
  aes(x = incurred_amount)
) +
  geom_histogram(
    bins = 50,
    color = "black"
  ) +
  labs(
    title = "Distribution of Incurred Claim Amounts",
    x = "Incurred Claim Amount ($)",
    y = "Number of Claims"
  ) +
  theme_minimal()

# Display histogram
print(severity_distribution_plot)

# Save histogram
ggsave(
  filename = file.path(
    project_path,
    "outputs",
    "r_claim_severity_distribution.png"
  ),
  plot = severity_distribution_plot,
  width = 11,
  height = 6,
  dpi = 300
)


# Step 11C: Compare observed claim amounts to a uniform distribution
#
# Exploratory data analysis in Step 11B showed that incurred claim
# amounts appeared approximately uniformly distributed.
#
# Supporting observations included:
# - Histogram showed relatively even frequencies across the range.
# - Mean and median were nearly identical.
# - Skewness was close to zero.
#
# This step evaluates the uniform distribution assumption using
# a Q-Q plot comparing observed and theoretical uniform quantiles.


# Extract incurred claim amounts
claim_amounts <- claims$incurred_amount


# Generate theoretical uniform quantiles
uniform_quantiles <- qunif(
  ppoints(length(claim_amounts)),
  min = 50,
  max = 10000
)


# Define output file path
uniform_qq_file <- file.path(
  project_path,
  "outputs",
  "r_uniform_claim_severity_qq.png"
)


# Save uniform Q-Q plot
png(
  filename = uniform_qq_file,
  width = 1200,
  height = 800,
  res = 120
)

# Create Q-Q plot
qqplot(
  uniform_quantiles,
  claim_amounts,
  main = "Uniform Q-Q Plot of Incurred Claim Amounts",
  xlab = "Theoretical Uniform Quantiles ($)",
  ylab = "Observed Claim Amount Quantiles ($)"
)

# Add reference line
abline(
  a = 0,
  b = 1,
  col = "red",
  lwd = 2
)

# Close graphics device and save file
dev.off()


# Display Q-Q plot in RStudio
qqplot(
  uniform_quantiles,
  claim_amounts,
  main = "Uniform Q-Q Plot of Incurred Claim Amounts",
  xlab = "Theoretical Uniform Quantiles ($)",
  ylab = "Observed Claim Amount Quantiles ($)"
)

abline(
  a = 0,
  b = 1,
  col = "red",
  lwd = 2
)


# Step 12A: Analyze claim severity by line of business and state

severity_summary <- claims %>%
  group_by(line_of_business, state) %>%
  summarise(
    claim_count = n(),
    average_severity = mean(incurred_amount),
    median_severity = median(incurred_amount),
    standard_deviation = sd(incurred_amount),
    minimum_severity = min(incurred_amount),
    maximum_severity = max(incurred_amount),
    .groups = "drop"
  ) %>%
  arrange(line_of_business, state)

# Display all columns and all 24 combinations
print(severity_summary, n = 24, width = Inf)



# Step 12B.1: Permutation ANOVA for claim severity by line of business

# Set seed to make results reproducible
set.seed(123)

# Store the observed claim severity and group labels
severity <- claims$incurred_amount
groups <- claims$line_of_business

# Calculate the observed ANOVA F-statistic
observed_F <- summary(aov(severity ~ groups))[[1]][["F value"]][1]

# Run 9,999 permutations
num_permutations <- 9999

permuted_F <- replicate(num_permutations, {
  permuted_severity <- sample(severity, replace = FALSE)
  
  summary(aov(permuted_severity ~ groups))[[1]][["F value"]][1]
})

# Calculate permutation p-value
permutation_p_value <- (
  1 + sum(permuted_F >= observed_F)
) / (num_permutations + 1)

# Display results
cat("Permutation ANOVA: Claim Severity by Line of Business\n")
cat("Observed F-statistic:", observed_F, "\n")
cat("Number of permutations:", num_permutations, "\n")
cat("Permutation p-value:", permutation_p_value, "\n")

# Interpretation:
# The permutation p-value (0.7068) exceeds the 0.05 significance level.
# We fail to reject the null hypothesis.
# There is insufficient evidence that average incurred claim severity
# differs across Commercial, Medicaid, and Medicare Advantage.



# Step 12B.2: Permutation ANOVA for claim severity by state

# Set seed to make results reproducible
set.seed(123)

# Store the observed claim severity and group labels
severity <- claims$incurred_amount
groups <- claims$state

# Calculate the observed ANOVA F-statistic
observed_F <- summary(aov(severity ~ groups))[[1]][["F value"]][1]

# Run 9,999 permutations
num_permutations <- 9999

permuted_F <- replicate(num_permutations, {
  permuted_severity <- sample(severity, replace = FALSE)
  
  summary(aov(permuted_severity ~ groups))[[1]][["F value"]][1]
})

# Calculate permutation p-value
permutation_p_value <- (
  1 + sum(permuted_F >= observed_F)
) / (num_permutations + 1)

# Display results
cat("Permutation ANOVA: Claim Severity by State\n")
cat("Observed F-statistic:", observed_F, "\n")
cat("Number of permutations:", num_permutations, "\n")
cat("Permutation p-value:", permutation_p_value, "\n")

# Interpretation:
# The permutation p-value (0.3266) exceeds the 0.05 significance level.
# We fail to reject the null hypothesis.
# There is insufficient evidence that average incurred claim severity
# differs across the eight states.



# Step 12C.1: Calculate historical claim frequency and severity

lob_frequency_severity <- claims %>%
  group_by(line_of_business) %>%
  summarise(
    claim_count = n(),
    total_incurred = sum(incurred_amount),
    average_severity = mean(incurred_amount),
    .groups = "drop"
  ) %>%
  left_join(
    enrollment %>%
      left_join(
        members %>% select(member_id, line_of_business),
        by = "member_id"
      ) %>%
      group_by(line_of_business) %>%
      summarise(
        member_months = sum(member_months),
        .groups = "drop"
      ),
    by = "line_of_business"
  ) %>%
  mutate(
    claim_frequency_per_1000 = (
      claim_count / member_months
    ) * 1000,
    historical_claims_pmpm = (
      claim_count * average_severity
    ) / member_months
  )

# Display results
print(lob_frequency_severity, width = Inf)



# Step 12C.2: Calculate model-predicted claim frequency

# Generate predicted claim counts for each member
frequency_data$predicted_claim_count <- predict(
  frequency_model,
  newdata = frequency_data,
  type = "response"
)

# Calculate predicted frequency by line of business
predicted_frequency <- frequency_data %>%
  group_by(line_of_business) %>%
  summarise(
    predicted_claims = sum(predicted_claim_count),
    member_months = sum(member_months),
    predicted_frequency_per_1000 = (
      predicted_claims / member_months
    ) * 1000,
    .groups = "drop"
  )

# Display results
print(predicted_frequency, width = Inf)



# Step 12C.3: Calculate modeled claims PMPM

modeled_claims_pmpm <- predicted_frequency %>%
  left_join(
    lob_frequency_severity %>%
      select(line_of_business, average_severity),
    by = "line_of_business"
  ) %>%
  mutate(
    modeled_claims_pmpm = (
      predicted_frequency_per_1000 / 1000
    ) * average_severity
  )

# Display results
print(modeled_claims_pmpm, width = Inf)

# Interpretation:
# Modeled claims PMPM is nearly identical to historical claims PMPM.
# This is expected because the Poisson frequency model was fitted
# using the same dataset being evaluated.
# Historical average claim severity was also used in the calculation.
# These results demonstrate the actuarial frequency-severity
# relationship but do not establish independent predictive accuracy.


# Step 12D.1: Establish baseline claims PMPM

sensitivity_baseline <- lob_frequency_severity %>%
  select(
    line_of_business,
    historical_claims_pmpm,
    average_severity
  ) %>%
  left_join(
    predicted_frequency %>%
      select(
        line_of_business,
        predicted_frequency_per_1000
      ),
    by = "line_of_business"
  ) %>%
  mutate(
    baseline_modeled_pmpm = (
      predicted_frequency_per_1000 / 1000
    ) * average_severity
  )

print(sensitivity_baseline, width = Inf)



# Step 12D.2: Create frequency and severity sensitivity scenarios

sensitivity_scenarios <- sensitivity_baseline %>%
  tidyr::crossing(
    frequency_change = c(0, 0.05, 0.10),
    severity_change = c(0, 0.05, 0.10)
  ) %>%
  mutate(
    adjusted_frequency = predicted_frequency_per_1000 *
      (1 + frequency_change),
    
    adjusted_severity = average_severity *
      (1 + severity_change),
    
    adjusted_claims_pmpm = (
      adjusted_frequency / 1000
    ) * adjusted_severity,
    
    pmpm_change = adjusted_claims_pmpm -
      baseline_modeled_pmpm,
    
    pmpm_percentage_change = (
      adjusted_claims_pmpm /
        baseline_modeled_pmpm - 1
    ) * 100
  ) %>%
  select(
    line_of_business,
    frequency_change,
    severity_change,
    adjusted_frequency,
    adjusted_severity,
    adjusted_claims_pmpm,
    pmpm_change,
    pmpm_percentage_change
  )

print(sensitivity_scenarios, n = 30, width = Inf)


# Step 12D.3: Visualize frequency and severity sensitivity

sensitivity_scenarios <- sensitivity_scenarios %>%
  mutate(
    scenario = paste0(
      "Freq ",
      frequency_change * 100,
      "% / Sev ",
      severity_change * 100,
      "%"
    )
  )

sensitivity_plot <- ggplot(
  sensitivity_scenarios,
  aes(
    x = scenario,
    y = pmpm_percentage_change,
    fill = line_of_business
  )
) +
  geom_col(position = "dodge") +
  labs(
    title = "Claims PMPM Sensitivity Analysis",
    subtitle = "Impact of Changes in Claim Frequency and Severity",
    x = "Sensitivity Scenario",
    y = "Change in Claims PMPM (%)",
    fill = "Line of Business"
  ) +
  theme_minimal() +
  theme(
    axis.text.x = element_text(
      angle = 45,
      hjust = 1,
      size = 8
    ),
    plot.margin = margin(
      t = 10,
      r = 20,
      b = 20,
      l = 30
    )
  )

print(sensitivity_plot)

ggsave(
  filename = file.path(
    project_path,
    "outputs",
    "r_frequency_severity_sensitivity.png"
  ),
  plot = sensitivity_plot,
  width = 13,
  height = 7,
  dpi = 300
)


# Step 12D.4: Interpretation of sensitivity analysis
#
# Claims PMPM increases as claim frequency and average severity increase.
# A 5% increase in either frequency or severity independently results
# in a 5% increase in modeled claims PMPM.
# When both increase by 5%, claims PMPM increases by 10.25%.
# When both increase by 10%, claims PMPM increases by 21%.
#
# This analysis demonstrates the multiplicative relationship between
# claim frequency and severity and their combined impact on pricing.
# These are illustrative sensitivity scenarios, not forecasts of
# actual future changes in claims experience.


# Step 12D.5: Export frequency and severity sensitivity results

readr::write_csv(
  sensitivity_scenarios,
  file.path(
    project_path,
    "outputs",
    "r_frequency_severity_sensitivity.csv"
  )
)