const { defineConfig } = require('cypress');

module.exports = defineConfig({
  e2e: {
    baseUrl: 'https://www.saucedemo.com',
    viewportWidth: 1366,
    viewportHeight: 900,
    video: false,
    setupNodeEvents(on, config) {
      return config;
    },
  },
});
