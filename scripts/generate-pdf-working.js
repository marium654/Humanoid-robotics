/**
 * Working PDF Generation Script for Physical AI & Humanoid Robotics Book
 *
 * This script uses Puppeteer to generate a PDF from the built Docusaurus site.
 */

const puppeteer = require('puppeteer');
const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

async function generatePDF() {
  console.log('Starting PDF generation for Physical AI & Humanoid Robotics Book...');

  // Build the site first
  console.log('Building Docusaurus site...');
  execSync('npm run build', { stdio: 'inherit' });

  console.log('Launching Puppeteer browser...');
  const browser = await puppeteer.launch({
    headless: true, // Set to false for debugging
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--disable-web-security',
      '--disable-features=VizDisplayCompositor'
    ]
  });

  const page = await browser.newPage();

  // Set viewport to A4 size
  await page.setViewport({
    width: 816, // A4 width in pixels at 96 DPI
    height: 1056, // A4 height in pixels at 96 DPI
    deviceScaleFactor: 1,
  });

  // Serve the built site
  console.log('Starting local server for built site...');
  const serverProcess = execSync('npx serve build', { detached: true });

  // Wait a moment for the server to start
  await new Promise(resolve => setTimeout(resolve, 3000));

  try {
    // Navigate to the main page
    console.log('Loading book content...');
    await page.goto('http://localhost:3000', {
      waitUntil: 'networkidle2',
      timeout: 30000 // 30 second timeout
    });

    console.log('Generating PDF...');
    const pdf = await page.pdf({
      format: 'A4',
      printBackground: true,
      margin: {
        top: '20px',
        bottom: '20px',
        left: '20px',
        right: '20px'
      }
    });

    // Write the PDF to file
    const outputPath = path.join(__dirname, '..', 'physical-ai-book.pdf');
    await fs.promises.writeFile(outputPath, pdf);

    console.log(`PDF successfully generated at: ${outputPath}`);
  } catch (error) {
    console.error('Error generating PDF:', error);
    throw error;
  } finally {
    // Close browser and kill server process
    await browser.close();

    // Kill the serve process
    if (serverProcess) {
      process.kill(-serverProcess.pid); // Kill the entire process group
    }

    console.log('PDF generation completed.');
  }
}

// Run the PDF generation
generatePDF().catch(console.error);