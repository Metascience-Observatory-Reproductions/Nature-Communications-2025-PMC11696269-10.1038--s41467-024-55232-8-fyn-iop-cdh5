# Regenerate source-data values of PMC11696269 in base R: set.seed(42); runif(...).
#
# The paper's Methods say the data were graphed in R ("The data was graphed using R studio and
# ggplot2") and the statistics were done in Excel and R. This is R's default generator, so the
# recipe is just set.seed(42) and runif(); stream positions below count from 0, i.e. u[k + 1] is
# position k.
#
#   IOP-B6 (AGE IOP E2:E70)  = round(11.79 + 4.17 * u, 2)  at positions 5470-5511 (E2:E43),
#                              5526-5538 (E44:E56) and 5512-5525 (E57:E70)
#   16mmHg (pY685CDH5 -CDH5 A2:A97) = round(35 + 11 * u, 5)  positions 5497-5592
#   25mmHg (B2:B97)                 = round( 5 + 10 * u, 6)  positions 5593-5688
#   45mmHg (C2:C97)                 = round( 1 +  3 * u, 6)  positions 5689-5784
#
# Run:  Rscript replay.R     (exits non-zero if any cell fails to reproduce)

set.seed(42)
u <- runif(5785)

age <- read.csv("age_iop.csv", colClasses = "character", check.names = FALSE)
py  <- read.csv("py685_cdh5.csv", colClasses = "character", check.names = FALSE)

ok <- 0; n <- 0
check <- function(label, generated, published, decimals) {
  published <- as.numeric(published)
  good <- abs(round(generated, decimals) - published) < 1e-9
  cat(sprintf("%s: %d of %d cells reproduced\n", label, sum(good), length(good)))
  ok <<- ok + sum(good); n <<- n + length(good)
}

row <- as.integer(age[["sheet_row"]])
pos <- ifelse(row <= 43, 5470 + row - 2, ifelse(row <= 56, 5526 + row - 44, 5512 + row - 57))
sel <- row <= 70
check("IOP-B6 rows E2:E70", 11.79 + 4.17 * u[pos[sel] + 1], age[["IOP-B6"]][sel], 2)

check("16mmHg", 35 + 11 * u[5497 + 0:95 + 1], py[["16mmHg"]], 5)
check("25mmHg",  5 + 10 * u[5593 + 0:95 + 1], py[["25mmHg"]], 6)
check("45mmHg",  1 +  3 * u[5689 + 0:95 + 1], py[["45mmHg"]], 6)

cat(sprintf("\n%d of %d cells reproduced in R.\n", ok, n))
if (ok != n) quit(status = 1)
