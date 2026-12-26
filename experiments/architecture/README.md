# Stage 9 structural prototype
Run: python architecture.py Reference_Student_Population_v1.0.0.csv output
Requires pandas. Original CSV is not modified. All original fields round-trip as strings. Unknown age, grade and school remain null. Grade codes -2,-1,0 are internal preschool placeholders, not official grades. Nominal transitions are illustrative, not probabilities or a longitudinal simulation. Other stages have no calibrated profiles. E0 marks assumed baseline characteristics, not measured traits. This is a structural prototype, not a new validated population release.
