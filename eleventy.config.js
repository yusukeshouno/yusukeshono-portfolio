export default function (eleventyConfig) {
  // Pass through CSS (including et-book fonts under src/css/et-book/)
  eleventyConfig.addPassthroughCopy("src/css");

  // Pass through Decap CMS admin (public/admin → _site/admin)
  eleventyConfig.addPassthroughCopy({ "public/admin": "admin" });

  // Standalone picture book site (public/neutrino → _site/neutrino)
  eleventyConfig.addPassthroughCopy({ "public/neutrino": "neutrino" });

  // ちょうひもりろんの えほん (public/chohimo → _site/chohimo)
  eleventyConfig.addPassthroughCopy({ "public/chohimo": "chohimo" });

  // Date formatting filter
  eleventyConfig.addFilter("dateFormat", (date) => {
    return new Date(date).toLocaleDateString("en-US", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  });

  // Year filter
  eleventyConfig.addFilter("year", (date) => {
    return new Date(date).getFullYear();
  });

  // ISO date filter (for Atom feed)
  eleventyConfig.addFilter("isoDate", (date) => {
    return new Date(date).toISOString();
  });

  // Sort by year descending
  eleventyConfig.addFilter("sortByYear", (arr) => {
    return [...arr].sort((a, b) => (b.data.year || 0) - (a.data.year || 0));
  });

  // Unique years from CV entries, descending
  eleventyConfig.addFilter("uniqueYears", (entries) => {
    return [...new Set(entries.map((e) => e.year))].sort((a, b) => b - a);
  });

  // Filter CV entries by year, then sort within year by `sort` desc
  eleventyConfig.addFilter("filterByYear", (entries, year) => {
    return entries
      .filter((e) => e.year === year)
      .sort((a, b) => (a.sort < b.sort ? 1 : a.sort > b.sort ? -1 : 0));
  });

  // Limit filter for arrays
  eleventyConfig.addFilter("limit", (arr, count) => {
    return arr.slice(0, count);
  });

  // Filter drafts in production
  eleventyConfig.addPreprocessor("drafts", "*", (data, content) => {
    if (data.draft && process.env.ELEVENTY_RUN_MODE === "build") {
      return false;
    }
  });

  return {
    dir: {
      input: "src",
      output: "_site",
      includes: "_includes",
      data: "_data",
    },
    markdownTemplateEngine: "njk",
    htmlTemplateEngine: "njk",
  };
}
