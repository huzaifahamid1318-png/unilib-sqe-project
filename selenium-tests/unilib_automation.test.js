// File: unilib_automation.test.js
// SE3002 - Software Quality Engineering | Assignment 3 (Task 4: Selenium Web Automation)

const { Builder, By, until } = require('selenium-webdriver');
const assert = require('assert');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://127.0.0.1:5000';
const SCREENSHOT_DIR = path.join(__dirname, 'screenshots');

if (!fs.existsSync(SCREENSHOT_DIR)) {
    fs.mkdirSync(SCREENSHOT_DIR);
}

async function saveScreenshot(driver, filename) {
    const image = await driver.takeScreenshot();
    const filePath = path.join(SCREENSHOT_DIR, filename);
    fs.writeFileSync(filePath, image, 'base64');
    console.log(`   [Screenshot Saved]: screenshots/${filename}`);
}

function logResult(tcId, title, status, detail = '') {
    console.log(`\n==================================================`);
    console.log(`[${status}] ${tcId}: ${title}`);
    if (detail) console.log(`   Details: ${detail}`);
    console.log(`==================================================`);
}

// Helper to safely wait for redirect and read the updated flash banner without stale reference
async function waitForFlashMessage(driver) {
    await driver.wait(until.urlContains('msg='), 5000);
    const flashMsg = await driver.wait(until.elementLocated(By.id('flash-msg')), 5000);
    await driver.wait(until.elementIsVisible(flashMsg), 5000);
    return await flashMsg.getText();
}

async function runUniLibAutomationTests() {
    let driver = await new Builder().forBrowser('chrome').build();
    await driver.manage().window().maximize();

    let passed = 0;
    let failed = 0;

    try {
        console.log('Starting UniLib Selenium WebDriver Automation Suite...\n');

        // ------------------------------------------------------------------
        // TEST CASE 1 (TC-05 - NEGATIVE TEST): Login with Invalid Password
        // ------------------------------------------------------------------
        try {
            await driver.get(BASE_URL);

            const idInput = await driver.wait(until.elementLocated(By.id('login-id')), 5000);
            const passInput = await driver.findElement(By.id('login-password'));
            const loginBtn = await driver.findElement(By.id('login-btn'));

            await idInput.clear();
            await idInput.sendKeys('22P-9001');
            await passInput.clear();
            await passInput.sendKeys('WrongPass');
            await loginBtn.click();

            const actualText = await waitForFlashMessage(driver);

            assert.strictEqual(actualText, 'Invalid Student ID or Password.');
            await saveScreenshot(driver, 'TC05_Negative_Invalid_Login.png');
            logResult('TC-05 (Negative)', 'Login with Invalid Password', 'PASS', `Verified Error: "${actualText}"`);
            passed++;
        } catch (err) {
            await saveScreenshot(driver, 'TC05_FAIL.png');
            logResult('TC-05 (Negative)', 'Login with Invalid Password', 'FAIL', err.message);
            failed++;
        }

        // ------------------------------------------------------------------
        // TEST CASE 2 (TC-04 - POSITIVE TEST): Login with Valid Credentials
        // ------------------------------------------------------------------
        try {
            await driver.get(BASE_URL);

            const idInput = await driver.wait(until.elementLocated(By.id('login-id')), 5000);
            const passInput = await driver.findElement(By.id('login-password'));
            const loginBtn = await driver.findElement(By.id('login-btn'));

            await idInput.clear();
            await idInput.sendKeys('22P-9001');
            await passInput.clear();
            await passInput.sendKeys('Pass@123');
            await loginBtn.click();

            const actualText = await waitForFlashMessage(driver);

            assert.ok(actualText.includes('Welcome back, Ali Khan!'), `Unexpected text: ${actualText}`);
            await saveScreenshot(driver, 'TC04_Positive_Valid_Login.png');
            logResult('TC-04 (Positive)', 'Login with Valid Student Credentials', 'PASS', `Verified Banner: "${actualText}"`);
            passed++;
        } catch (err) {
            await saveScreenshot(driver, 'TC04_FAIL.png');
            logResult('TC-04 (Positive)', 'Login with Valid Student Credentials', 'FAIL', err.message);
            failed++;
        }

        // ------------------------------------------------------------------
        // TEST CASE 3 (TC-06 - NEGATIVE BVA TEST): Add Book with 2-Char Title
        // ------------------------------------------------------------------
        try {
            const isbnInput = await driver.wait(until.elementLocated(By.id('book-isbn')), 5000);
            const titleInput = await driver.findElement(By.id('book-title'));
            const authorInput = await driver.findElement(By.id('book-author'));
            const addBtn = await driver.findElement(By.id('add-book-btn'));

            await isbnInput.clear();
            await isbnInput.sendKeys('978-9999999901');
            await titleInput.clear();
            await titleInput.sendKeys('AI');
            await authorInput.clear();
            await authorInput.sendKeys('Stuart Russell');
            await addBtn.click();

            const actualText = await waitForFlashMessage(driver);

            assert.strictEqual(actualText, 'Book Title must be between 3 and 60 characters.');
            await saveScreenshot(driver, 'TC06_Negative_BVA_ShortTitle.png');
            logResult('TC-06 (Negative BVA)', 'Reject Book Title Below Min Boundary (2 chars)', 'PASS', `Verified Error: "${actualText}"`);
            passed++;
        } catch (err) {
            await saveScreenshot(driver, 'TC06_FAIL.png');
            logResult('TC-06 (Negative BVA)', 'Reject Book Title Below Min Boundary (2 chars)', 'FAIL', err.message);
            failed++;
        }

        // ------------------------------------------------------------------
        // TEST CASE 4 (TC-07 - POSITIVE BVA TEST): Add Book with 3-Char Title
        // ------------------------------------------------------------------
        try {
            const isbnInput = await driver.wait(until.elementLocated(By.id('book-isbn')), 5000);
            const titleInput = await driver.findElement(By.id('book-title'));
            const authorInput = await driver.findElement(By.id('book-author'));
            const addBtn = await driver.findElement(By.id('add-book-btn'));

            const uniqueIsbn = '978-' + Date.now().toString().slice(-10);

            await isbnInput.clear();
            await isbnInput.sendKeys(uniqueIsbn);
            await titleInput.clear();
            await titleInput.sendKeys('SQL');
            await authorInput.clear();
            await authorInput.sendKeys('Ben Forta');
            await addBtn.click();

            const actualText = await waitForFlashMessage(driver);

            assert.strictEqual(actualText, 'Book added to catalog.');
            await saveScreenshot(driver, 'TC07_Positive_BVA_ValidBook.png');
            logResult('TC-07 (Positive BVA)', 'Add Book at Exact Min Boundary (3 chars)', 'PASS', `Verified Banner: "${actualText}" (ISBN: ${uniqueIsbn})`);
            passed++;
        } catch (err) {
            await saveScreenshot(driver, 'TC07_FAIL.png');
            logResult('TC-07 (Positive BVA)', 'Add Book at Exact Min Boundary (3 chars)', 'FAIL', err.message);
            failed++;
        }

    } finally {
        console.log(`\n**************************************************`);
        console.log(`AUTOMATION SUMMARY: Total = ${passed + failed} | Passed = ${passed} | Failed = ${failed}`);
        console.log(`**************************************************\n`);
        await driver.quit();
    }
}

runUniLibAutomationTests();