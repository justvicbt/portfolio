# Text to paste into the OSF form "Secondary Data Preregistration"

Each heading is a question of the form (* = required). Paste only the text below it. The answers are in plain text, because the boxes may not display tables or bold.

---

# METADATA

## Title *
Does volatility targeting move at the wrong time during market declines? A test on the US stock market, 1885–1984

## Description *
Volatility targeting reduces market exposure when volatility rises. This study asks whether, during market declines, these exposure changes protect less than a constant exposure with the same mean. The hypothesis was formed on seven stock indices and replicated, but not demonstrated, on eight others, mostly during the same crises. The test uses daily US data for 1885–1984, whose history is known but on which the effect has not been measured in this project. No return of these data had been computed when this text was deposited.

Only the text deposited here is authoritative. The two attached archives (code; protocols and results cited, in French) are supporting documents.

Labels used in this text:
- E15, E30, E45 to E49: numbered experiments. H49 to H86: hypotheses. D18, D19: decisions. NP-35: a power study. All are in the public repository, in French.
- Review no. 5: the fifth critical review of the project, received in December 2026, written by an AI (see "Effect size").

## Contributors *
Victor Bessaguet, independent researcher. Code, writing and review assisted by two AIs; human review by the author; no external human review to date. Decisions and protocols approved by the author.

## License *
CC-By Attribution 4.0 International

## Subject *
(To be chosen in the OSF list; the closest headings are finance and econometrics.)

## Tags
volatility targeting, market declines, timing, constant exposure

---

# STUDY INFORMATION

## Research questions *
1. During dated declines of at least 10%, do the exposure changes of volatility targeting protect less than a constant exposure with the same mean?
2. Does this effect depend on the speed of the decline?

## Hypotheses *
H86, primary, directional. The average timing effect is negative, and below the 5th percentile of GARCH and GJR nulls. Origin: formed on seven indices (E46, E48), replicated but not demonstrated on eight others (E49).

H84, secondary, directional. The timing effect increases with the speed of the decline, above the 95th percentile of both nulls. Origin: E46; not replicated on 49 industries (E30).

H49, descriptive. Difference in 95% CDaR between volatility targeting and buy and hold, in each of the two US windows. An interval is reported, with no verdict.

Order decided before any reading of the reserve (D18, 23 December 2026): H86 comes before H84 because H84 was not replicated (E30), because the margin of E46 is thinner since its erratum, and because E49 replicated H86.

Hypotheses withdrawn before any reading of the reserve. They are not tested, and not refuted:
- H49 extended v2 (targeting versus buy and hold over 1885–1925, with cash and variants): outside the question; the window is still described by H49.
- H55 v2 (a trend filter reduces CDaR): power too low; the interval excludes zero in at most 5% of simulated histories (E45).
- H65 v2 (a law predicts protection episode by episode): power too low; a correlation of about 0.68 would be needed (NP-35); outside the question.
- H73 (the CDaR difference of the CAC 40 falls within a predicted interval): outside the question.
- H78 (the CDaR difference of 1926–1984 falls within an interval taken from the literature): outside the question.

---

# DATA DESCRIPTION

## Datasets used *
Three daily series. The first two form "the reserve": data set aside for this test.
1. Primary. Schwert (1990), daily returns of US stocks, 17 February 1885 to 31 December 1925, 12,155 days.
2. Primary. Kenneth French, daily US market, 1 July 1926 to 31 December 1984, 15,821 days.
3. Secondary. CAC 40, March 1990 to 16 December 2026 (troughs after 2007), Yahoo Finance.
January to June 1926 is not covered.

State of the data: downloaded and frozen. Only their structure has been read (dates, number of rows, empty fields). No return has been computed.

Format check, 24 December 2026: the raw text of the three files was compared with an expected pattern (number of rows and fields, headers, shape of the numbers, zero integer part in Schwert's file). No value was converted or displayed; the program only answered "conforms" to the nine checks. The check will be repeated at launch, before the reading.

## Data availability *
The dataset is publicly available

## Data access
All three can be downloaded, but the files are not redistributed here.
- Schwert: author's web page; private use, no redistribution.
- Kenneth French: public, academic use, no redistribution.
- CAC 40: public.

## Data identifiers
- Schwert: https://www.billschwert.com/dstock.htm (file stkdatd.zip). SHA-256: 34841bb769160902e088b3cfe4ed34704cd1190db2811024f8f01fce03f71289
- Kenneth French: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip. SHA-256: 22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa
- CAC 40: Yahoo Finance, symbol ^FCHI. SHA-256 of the CSV file: 1160f19e2e16f5f46208fbe1c6137d6e1b654947b544c10e5cbba1f52b2dce06

## Access date *
Schwert: 21 December 2026. Kenneth French: 19 December 2026. CAC 40: 19 December 2026.

## Data collection procedures *
Schwert: Dow Jones composite, then S&P composite; dividends are estimated from monthly data. Kenneth French: capitalisation-weighted index including dividends. CAC 40: price index.

## Codebook
Schwert: each line gives the date, the total return, the capital return and the dividend return, as fractions; the first return is used. Kenneth French: the market return is Mkt-RF + RF, in percent. CAC 40: date and closing price.

---

# VARIABLES

## Manipulated variables
None. This is an observational study.

## Measured variables *
Exposure: min(1, σ*/σ̂), where σ̂ is an exponentially weighted volatility (span 20), applied to the return of day t + 2, with a cost of 10 basis points per unit of position change. σ* = 1990–2007 median for the S&P 500, unchanged (D19): 12.68% per year (0.126762). For the CAC 40, its own 1990–2007 median, which will only be known at the reading. Cash earns 0%, as in E46 to E49.

Annualisation: volatility is annualised with 252 sessions per year, as in E46 to E49. The reserve has more, because of Saturdays: about 297 per year in 1885–1925 and 270 in 1926–1984. Annual volatility is therefore underestimated there by about 8% and 3%, and exposure is slightly higher than with the right number of sessions. The nulls have the same calendar and the same computation.

Episode: decline dated with the Pagan and Sossounov algorithm, loss of at least 10%, in each US window separately. CAC 40: dated on the whole series since 1990, keeping only troughs after 2007, so as not to lose the 2008 crisis, whose peak is in 2007.

Timing effect (outcome for H86): share of the loss avoided, minus the share avoided by a constant exposure equal to the mean held during the episode. With and without costs.

Gap with the mean exposure of the whole period: the same comparison, with a constant exposure equal to the mean of the whole period. It is given in points: hundredths of the episode's loss.

Speed (for H84): loss per month of 21 sessions.

CDaR (for H49): conditional drawdown at risk, the mean of the worst 5% of daily drawdowns.

## Missing data
No empty cell. The exchange was closed from 30 July to 12 December 1914 (135 days): no interpolation. The return at reopening counts as one session, with the position set before the closure.

## Unit of analysis
The episode. Expected number: 17 to 21 over US 1885–1984 (simulated); 31 declines without a loss filter according to published dates. About 4 for the CAC 40.

## Statistical outliers
None is removed. Saturdays count as sessions.

## Sampling weights
Not applicable. Each episode has the same weight.

---

# KNOWLEDGE OF DATA

## Prior Publication/Dissemination
None by the author on these data.

## Prior knowledge *
1. WHAT THE AUTHOR AND THE PROJECT ALREADY KNOW
- Dates of the declines: the monthly peaks and troughs of 1885–2010 published by Maheu, McCurdy and Song (2010, Table 2) were copied into the code to compute power. The number and approximate dates of the declines are therefore known.
- Exploration elsewhere: the effect was measured on fifteen indices, 1990–2026 (−0.099, then −0.069), and on 49 industries, 1990–2007 (−0.08).
- The CAC 40 is not independent: the AEX and the IBEX 35, in E49, share its crises and a few companies.

2. WHAT THE TWO AIs ALREADY KNOW
- The assistant wrote the code and suggested analyses. Its training data contain the history of the US stock market.
- Review no. 5 is also an AI. It suggested analyses and also knows the history of the US stock market. It had no access to any reserve file. What follows applies to both.
Written by the assistant from memory, without checking and without consulting the files:
- 1929–1932: peak in early September 1929; falls of about 13% and 12% on 28 and 29 October; a recovery of nearly half until April 1930; then a decline until the summer of 1932, close to −90% for the Dow Jones; very high volatility, and violent rebounds during the decline (including the summer of 1932 and March 1933).
- Other declines: panics of 1893 and 1907, closure of 1914, 1919–1921, 1937–1938, 1973–1974.
- Likely consequence: violent rebounds while volatility is high, hence while exposure is low, favour H86. It cannot be ruled out that this knowledge influenced their suggestions.
- The effect itself is not known: no measure of timing within these declines was found in the literature read.

3. PRIOR CONTRARY TO H86
Moreira and Muir (2017, Journal of Finance) study the US market since 1926, hence part of the reserve. They argue that the strategy reduces risk in a crash and buys back when volatility falls, capturing much of the expected return. They write that it worked well through several crises, including the Great Depression. Their measure is not ours (monthly Sharpe ratio and alpha, no dated declines), but their conclusion points the other way.

4. STUDIES READ WHOSE DATA OVERLAP THE RESERVE OR THE CAC 40
All the project's reading notes were reviewed on 24 December 2026. "Contrary" means rather against H86. "French" means Kenneth French's data, the source of the 1926–1984 window.
- Moreira and Muir 2017. US market (French), monthly with daily variance, 1926–2015; subsamples 1926–1955 and 1956–1985. Working paper, read in part. Positive alpha on the market; factor portfolios: positive alphas in each subsample, weaker in 1956–1985; less risk in recessions. Contrary.
- Harvey et al. 2018. US equities, daily French data since July 1926 (same source as the 1926–1984 window), statistics 1927–2017. Author's text, read in part; online supplements not read. Sharpe ratio from 0.40 to 0.48–0.51; smaller extreme monthly losses; smaller maximum loss, stated without a figure in the text; details in a supplement not read. Rather contrary; mean exposure not equal (higher with targeting).
- Dreyer and Hubrich 2019. US equities, daily, data since 1926, results 1929–2018. Online text, read in part; appendices not read. Sharpe ratio better by 20 to 30% for holding periods up to a quarter; thinner tails; opportunities lost by reducing risk during crises, not measured. Rather contrary; acknowledges a cost.
- Rickenberg 2019. US market (French), November 1929 to 2018, in an appendix; DAX otherwise. Full text, read in part. Strategies switching between volatility and CVaR targets: return close to the market, volatility and maximum loss clearly lower. Rather contrary; mean exposure not equal.
- Cederburg et al. 2020. US market (French), August 1926 to 2016, among 103 strategies. Full text, read in part. Market: Sharpe ratio from 0.42 to 0.51 over the full sample (p = 0.30), but 0.42 against 0.46 in real time (market with and without its managed version). Mixed; does not measure declines.
- Wang and Yan 2021. US market (French), August 1926 to 2018, among 103 strategies. Full text, read in part. Positive alpha of targeting on the market. Rather contrary; does not measure declines.
- Xu 2024 (working paper related to the 2026 article). US market (French), July 1926 to 2020. Full text, read in part. The plain strategy suffers a large drawdown in the early 1940s; final gains close to the market's. Mixed; another mechanism (time-varying target).
- Bongaerts et al. 2020. Futures or indices of 10 markets, including France and the US, daily 1972–2019, strategies 1982–2019. Full text, read in part. Conventional targeting: maximum loss reduced by 3.6 points in France and 7.0 in the US; Sharpe ratio unchanged in France. Rather contrary; mean exposure not equal.
- Liu, Tang and Zhou 2019. US market, period not verified. Abstract only. Maximum losses of 68 to 93% once the bias is corrected; beats the market only during the financial crisis. Rather favourable; does not measure timing.
- Kaminski and Lo 2014. US equities, monthly, 1950–2004, and 1926–2004 for a regime model. 2007 working paper, read in part. Stop-loss rules, no targeting. Neutral.
- Shu et al. 2024. S&P 500 and two other indices, 1970–2023, test 1990–2023. Preprint. A regime detector, no targeting. Neutral.
- Dao et al. 2016. S&P 500 futures, 1983–2015. Text read by an agent. Trend following; two years of overlap. Neutral.
- Chen 2026. S&P 500 since 1950 and CAC 40, daily. Text read in part, by an agent. Duration of declines and recoveries, no targeting. Neutral.
- Pagan and Sossounov 2003. US, monthly, 1835–1997. Full text. Dating method; duration and size of declines. Neutral; provides the dating.
- Maheu, McCurdy and Song 2010. US, 1885–2010. Working paper. Dates of peaks and troughs. Neutral; dates known.
Overlap that could not be checked (period or markets not read): Kim, Tse and Wald 2016; Imai 2026; Lai 2026; Kurth et al. 2026; the thirteen ETFs of Girgin 2026.

Overall results of volatility targeting over 1926–1984 are therefore known. No study read measures the timing effect within declines, at equal mean exposure. No study of targeting that was read covers 1885–1925: all those whose period is known start in 1926 or later. The period could not be checked for the four studies read as abstracts only (Liu, Kim, Imai, Lai).

---

# ANALYSES

## Statistical models *
NULLS. GARCH(1,1) and GJR fitted on logarithmic returns, recentred shocks, converted back to simple returns (protocol E45c, in French: https://github.com/justvicbt/portfolio/blob/359cf810a753c1f85fa10eb5c3f56cc55acdd153/projets/regimes/docs/protocoles/E45c_simulateur_final.md). 5,000 histories each, same dating, same strategy, at the actual lengths.
- Fitting period (D19, decided on 23 December 2026): each window of the reserve, at launch, by the same code; 1990–2007 parameters as a secondary analysis. In simulations, this option keeps 5.5% false alarms in a calm world and in a turbulent one; the other drops to 1.5% in a turbulent world and loses up to 23 points of power there. The fit reads the returns of the reserve, never the timing effect.
- CAC 40: nulls fitted on the whole dated series (1990–2026), then simulated, dated and filtered like the observed data; 1990–2007 parameters as a secondary analysis.

H86, PRIMARY. The average timing effect over the episodes of US 1885–1984 is compared with the 5th percentile of both nulls, with and without costs, and with its interval. The decision rule, the same as E49, is under "Inference criteria".

SECONDARY ANALYSES FOR H86 (D18), with their nulls, without effect on the verdict: gap with the mean exposure of the whole period; losses of 10 to 20, 20 to 35 and more than 35%; CAC 40. The loss brackets have already been seen on the fifteen indices: −15, +1 and +12 points, then −17, −1 and +11.

H84, SECONDARY. Spearman correlation between speed and timing effect, above the 95th percentile of both nulls; Fisher interval. The verdict on H86 does not depend on it.

H49, DESCRIPTIVE. Difference in CDaR by window, with an interval and no verdict.

CODE
- experiences/e15_test_final.py, locked (protocol E15, in French: https://github.com/justvicbt/portfolio/blob/359cf810a753c1f85fa10eb5c3f56cc55acdd153/projets/regimes/docs/protocoles/E15_test_final.md). Commit 63b5017 (63b50177d0d078ac04292cc38b5dfeb5b4a8dfdf, public repository justvicbt/portfolio, folder projets/regimes), the same as in E15. The code refuses to run if it differs from this commit.
- First attached archive, the code: osf_code_63b5017.zip, 112 files (code, tests, selected intervals), with no market data. SHA-256: 21c2970d3008471deda298a7929ea2bf01e8a7abeaf4e9ece30715523f26b14d
- Second attached archive, the protocols and results cited: osf_protocoles_359cf81.zip, 51 files (E15, E30, E45, E45b, E45c, E46, E48, E49, NP-35, register of hypotheses, universe rule of E49), taken from commit 359cf810a753c1f85fa10eb5c3f56cc55acdd153, in French. No price or return series: only computed results, including the dates and losses of the declines already studied. SHA-256: 32c3dc3731c910397d610ca24003c00e9c4e26aa6e0c7e3b08a4391c33b494c8
- Versions on the Mac that will run the test (recorded on 24 December 2026): Python 3.14.10, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, macOS 27.3 (arm64). requirements.txt gives the same versions of these three libraries, tested with Python 3.13 on Linux.

## Effect size
E49 gives −0.069. Smallest effect of interest: −0.05.

Predicted verdict for H86 (supported / partly supported / not supported / contradicted):
- Victor Bessaguet, author: no prediction
- Review no. 5: 40% / 5% / 52% / 3%. AI, Claude (Anthropic), a conversation separate from the assistant that wrote the code; version not specified
- Assistant (AI), written after reading the review's: 42% / 7% / 49% / 2%
The two AI predictions are not independent: same provider, similar training knowledge, and the second was written after reading the first.

## Statistical power
Simulated (protocol E45c). "Dispersion × 1.5" is power recomputed as if the spread between histories were 1.5 times larger than simulated, as a precaution. Each figure is for dispersion × 1, then × 1.5 in brackets.
- H86, US 1885–1984, the rule: 88% (80%) at −0.10; 63% (58%) at −0.075; 27% (34%) at −0.05.
- H86, US 1885–1984, "supported" (rule and interval): 86% (68%) at −0.10; 62% (46%) at −0.075; 26% (25%) at −0.05.
- H86, CAC 40, the rule: 41% (44%) at −0.10; 13% (23%) at −0.05.
- H84, US 1885–1984: 41% (46%) for a link of 0.50; 15% (26%) for 0.35.
H86 and H84 are therefore estimations, not confirmatory tests: neither reaches 80% with the cautious effect.

## Inference criteria
VERDICT FOR H86, on US 1885–1984:
- "Supported by the reserve": average effect negative and below the 5th percentile of both nulls, with and without costs, and interval entirely below zero.
- "Partly supported: a cost is not established": the same rule, without the interval.
- "Contradicted": average effect positive and interval entirely above zero.
- "Not supported": otherwise. With 27% power at −0.05, this result does not refute H86.

INTERVALS, chosen in advance on simulated data:
- H86, US 1885–1984: percentile ×1 (after a first failure at the control step, then an amendment on 4,000 new histories).
- H86, CAC 40: centred ×1.75; none below 3 episodes.
- H84, US 1885–1984: Fisher ×1.
- H49, by window: percentile ×1.25 for 1926–1984; percentile ×1.5 for 1885–1925. No verdict.

One-sided tests at 5%, without correction: there is a single primary hypothesis; everything else is secondary and reported as such.

## Assumption Violation/Model Non-Convergence
- Window with fewer than 3 episodes: not reported on its own; the analysis continues.
- GARCH or GJR fit at its bound: kept and flagged.
- Error in a secondary analysis: flagged, without stopping the rest. The primary result is saved before all secondary analyses.
- Technical failure (power cut, memory): resuming is allowed only with the same commit, the same file hashes and the same seeds, and is recorded in the reading log. Any other relaunch requires a written amendment.
- Before the reading, a safeguard checks that the code reproduces E48 to within 1e-9.

## Reliability and Robustness Testing
Declared, without effect on the verdict: costs × 2 and × 3; 1990–2007 parameters; each window alone; without the episode containing the 1914 closure; without the episodes whose trough falls between October 1929 and December 1932.

## Exploratory analysis
Everything else, reported as such. The reserve is read only once.

---

# FILES TO ATTACH
osf_code_63b5017.zip and osf_protocoles_359cf81.zip
