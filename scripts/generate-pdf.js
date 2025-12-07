/**
 * PDF Generation Script for Physical AI & Humanoid Robotics Book
 *
 * This script generates a PDF from the built Docusaurus site using Puppeteer.
 * It builds the site and converts the main page to PDF format.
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
    headless: 'new', // Use 'new' for latest Puppeteer versions
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage'
    ]
  });

  const page = await browser.newPage();

  try {
    // Navigate to the main page
    console.log('Loading book content...');
    await page.goto('http://localhost:3000', {
      waitUntil: 'networkidle2',
      timeout: 30000 // 30 second timeout
    });

    // Wait for page to fully load
    await page.waitForSelector('.navbar', { timeout: 10000 });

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
    console.log('Note: This PDF contains the main page. For complete book PDFs,');
    console.log('consider implementing a multi-page concatenation solution or');
    console.log('use the print-to-PDF feature in your browser for specific sections.');
  } catch (error) {
    console.error('Error generating PDF:', error);
    throw error;
  } finally {
    // Close browser
    await browser.close();
    console.log('PDF generation completed.');
  }
}

// Run the PDF generation
generatePDF().catch(console.error);