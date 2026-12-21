# Base R: synthetic phase-zero reference checks (not historical R13).
cp_upper <- function(k, n) if (k == n) 1 else qbeta(.95, k + 1, n - k)
bb_mass <- function(k, n, a, b) exp(lchoose(n, k) + lbeta(k + a, n - k + b) - lbeta(a, b))

alpha_nominal <- function(items) {
  items <- lapply(items, function(x) x[!is.na(x)])
  pairable <- items[lengths(items) >= 2L]
  vals <- unlist(pairable, use.names = FALSE)
  n <- length(vals)
  result <- list(alpha=NA_real_, items=length(items), pairable_items=length(pairable), n=n,
                 observed=NA_real_, expected=NA_real_)
  if (n < 2L) return(result)
  differing_pairs <- function(x) {
    tab <- as.numeric(table(x))
    length(x)^2 - sum(tab^2)
  }
  result$observed <- sum(vapply(pairable, function(x) differing_pairs(x)/(length(x)-1), numeric(1))) / n
  result$expected <- differing_pairs(vals) / (n * (n-1))
  if (result$expected > 0) result$alpha <- 1 - result$observed / result$expected
  result
}

floors <- c(29L, 149L, 299L)
caps <- c(.10, .02, .01)
stopifnot(all(mapply(cp_upper, 0, floors - 1L) > caps),
          all(mapply(cp_upper, 0, floors) <= caps),
          cp_upper(29, 29) == 1,
          abs(pbinom(11, 179, cp_upper(11, 179)) - .05) < 1e-10,
          max(abs(bb_mass(0:2, 2, 2, 3) - c(2, 2, 1)/5)) < 1e-12)

a <- alpha_nominal(list(c("A","A","A"), c("A","B"), c("B","B"), "C", NA))
stopifnot(a$alpha == .5, a$items == 5L, a$pairable_items == 3L, a$n == 7L,
          isTRUE(all.equal(a$observed, 2/7)), isTRUE(all.equal(a$expected, 4/7)),
          alpha_nominal(list(c("A","A"), c("B","B")))$alpha == 1,
          is.na(alpha_nominal(list(c("A","A"), c("A","A")))$alpha),
          is.na(alpha_nominal(list("A","B"))$alpha))

cat(R.version.string, "\n", sep="")
cat("One-sided 95% CP minimum n with zero false positives: ", paste(floors,collapse=", "), "\n", sep="")
cat("Beta-binomial (n=2, a=2, b=3): ", paste(bb_mass(0:2,2,2,3),collapse=", "), "\n", sep="")
cat(sprintf("Nominal alpha: %.2f; Do=%.9f; De=%.9f; %d/%d pairable items; %d ratings\n",
            a$alpha,a$observed,a$expected,a$pairable_items,a$items,a$n))
cat("Three independent synthetic check groups passed.\n")
