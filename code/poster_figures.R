# Poster charts: large type, few elements, same colors as the paper.
#
# Inputs:  data/Revised_Results.csv, data/WholeField_By_Group.csv
#          (written by code/revised_analysis.Rmd)
# Outputs: figures/poster/poster_02_effects.png,
#          figures/poster/poster_03_wholefield.png
#
# Run (from anywhere):  Rscript code/poster_figures.R

local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (!length(f)) f <- tryCatch(sys.frame(1)$ofile, error = function(e) NULL)
  if (length(f)) setwd(file.path(dirname(normalizePath(f)), ".."))
  if (!dir.exists("data")) stop("Set the working directory to the da-401 repository root.")
})

suppressPackageStartupMessages(library(ggplot2))
dir.create("figures/poster", showWarnings = FALSE, recursive = TRUE)

BLUE <- "#2a78d6"; GRAY <- "#9a9993"; INK <- "#0b0b0b"; INK2 <- "#52514e"; GRID <- "#e6e5e1"
theme_poster <- function() theme_minimal(base_size = 17) +
  theme(text = element_text(colour = INK), axis.text = element_text(colour = INK2, size = 15),
        axis.title = element_text(colour = INK2, size = 15),
        panel.grid.major = element_line(colour = GRID, linewidth = 0.5),
        panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(),
        plot.title = element_text(face = "bold", size = 19),
        plot.subtitle = element_text(colour = INK2, size = 14),
        plot.caption = element_text(colour = INK2, size = 12, hjust = 0),
        plot.title.position = "plot", plot.caption.position = "plot",
        legend.position = "none", plot.background = element_rect(fill = "white", colour = NA))

# ---- 02: adjusted Derby effect on each outcome ----
r <- read.csv("data/Revised_Results.csv")
keep <- c("Pull-Air% (pulled LD + FB)" = "Pull-Air% (primary)", "Pull%" = "Pull%",
          "Air% (LD + FB)" = "Air%", "HR/FB" = "HR/FB", "HR Pull%" = "HR Pull%")
r <- r[r$outcome %in% names(keep), ]
r$label <- factor(keep[r$outcome], levels = rev(keep))
r$sig <- ifelse(r$significant, "Significant", "Not significant")
r$ptxt <- sub("^-", "−", sprintf("%+.2f  (p = %s)", r$estimate, sub("^0", "", sprintf("%.3f", r$p))))
p2 <- ggplot(r, aes(estimate, label)) +
  geom_vline(xintercept = 0, colour = INK2, linewidth = 0.7) +
  geom_errorbar(aes(xmin = ci_low, xmax = ci_high, colour = sig), orientation = "y",
                width = 0.25, linewidth = 1.1) +
  geom_point(aes(colour = sig), size = 4.5) +
  geom_text(aes(x = ci_high, label = ptxt), hjust = -0.12, size = 4.8, colour = INK) +
  scale_colour_manual(values = c("Significant" = BLUE, "Not significant" = GRAY)) +
  scale_x_continuous(limits = c(-4, 21), breaks = seq(0, 15, 5)) +
  labs(title = "Participants pulled more, but not more in the air",
       subtitle = "Adjusted Derby-minus-control difference in first-to-second-half change",
       x = "Percentage points", y = NULL,
       caption = paste("Blue: significant. 95% CIs; HR/FB and HR Pull% use 97.5% CIs (Bonferroni).",
                       "71 matched pairs.", sep = "\n")) +
  theme_poster()
ggsave("figures/poster/poster_02_effects.png", p2, width = 7.5, height = 4.5, dpi = 300, bg = "white")

# ---- 03: whole-field vs pull-oriented, Bonferroni-adjusted ----
w <- read.csv("data/WholeField_By_Group.csv")
w <- w[w$outcome %in% c("Pull%", "Pull-Air%", "Oppo%"), ]
w$outcome <- factor(w$outcome, levels = c("Pull%", "Pull-Air%", "Oppo%"))
w$spray_group <- factor(w$spray_group, levels = c("Pull-oriented", "Whole-field"))
p3 <- ggplot(w, aes(estimate, spray_group)) +
  geom_vline(xintercept = 0, colour = INK2, linewidth = 0.7) +
  geom_errorbar(aes(xmin = ci_low_bonf, xmax = ci_high_bonf), orientation = "y",
                width = 0.25, linewidth = 1.1, colour = GRAY) +
  geom_point(size = 4.5, colour = GRAY) +
  facet_wrap(~outcome, nrow = 1) +
  scale_x_continuous(breaks = c(-4, 0, 4), limits = c(-6, 6)) +
  labs(title = "Whole-field hitters changed no more than pull hitters",
       subtitle = "Adjusted Derby-minus-control difference, by first-half approach",
       x = "Percentage points", y = NULL,
       caption = paste("Whole-field: first-half Pull% below the dataset average (44.9%), 36 pairs; pull-oriented: 35 pairs.",
                       "Bonferroni-adjusted 99.6% CIs for 12 comparisons; none excludes zero.", sep = "\n")) +
  theme_poster() +
  theme(strip.text = element_text(size = 16, face = "bold"), panel.spacing.x = unit(1.4, "lines"))
ggsave("figures/poster/poster_03_wholefield.png", p3, width = 7.5, height = 4.5, dpi = 300, bg = "white")
cat("Saved figures/poster/poster_02_effects.png and poster_03_wholefield.png\n")
