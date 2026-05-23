#!/usr/bin/env node
import { program } from 'commander';
import chalk from 'chalk';
import * as fs from 'fs';
import * as path from 'path';

interface FiveElement {
  bloodTypeMatch: boolean;
  crossMatchResult: boolean;
  volumeMatch: boolean;
  expiryCheck: boolean;
  rfidMatch: boolean;
}

interface VerifyResult {
  batchId: string;
  timestamp: string;
  bloodBagId: string;
  patientId: string;
  fiveElement: FiveElement;
  passed: boolean;
  warnings: string[];
  errors: string[];
}

interface VerificationReport {
  results: VerifyResult[];
  summary: {
    total: number;
    passed: number;
    blocked: number;
    passRate: string;
  };
}

function loadJsonFile(filePath: string): any {
  try {
    const absolutePath = path.resolve(filePath);
    const content = fs.readFileSync(absolutePath, 'utf-8');
    return JSON.parse(content);
  } catch (error) {
    console.error(chalk.red(`Error loading file ${filePath}: ${error}`));
    process.exit(1);
  }
}

function printFiveElementTable(result: VerifyResult): void {
  const { fiveElement, bloodBagId, patientId } = result;

  console.log(chalk.bold(`\n血袋: ${bloodBagId} | 患者: ${patientId}`));
  console.log('┌─────────────────────┬──────────┬────────────┐');
  console.log('│ 核验项              │ 结果     │ 状态       │');
  console.log('├─────────────────────┼──────────┼────────────┤');
  console.log(`│ ${chalk.bold('血袋血型 vs 患者血型')} │ ${fiveElement.bloodTypeMatch ? '✓ 匹配' : '✗ 不匹配'} │ ${fiveElement.bloodTypeMatch ? chalk.green('通过') : chalk.red('拦截')} │`);
  console.log('├─────────────────────┼──────────┼────────────┤');
  console.log(`│ ${chalk.bold('交叉配血结果')}       │ ${fiveElement.crossMatchResult ? '✓ 相容' : '✗ 不相容'} │ ${fiveElement.crossMatchResult ? chalk.green('通过') : chalk.red('拦截')} │`);
  console.log('├─────────────────────┼──────────┼────────────┤');
  console.log(`│ ${chalk.bold('血量核对')}          │ ${fiveElement.volumeMatch ? '✓ 符合' : '✗ 不符合'} │ ${fiveElement.volumeMatch ? chalk.green('通过') : chalk.yellow('警告')} │`);
  console.log('├─────────────────────┼──────────┼────────────┤');
  console.log(`│ ${chalk.bold('有效期核对')}        │ ${fiveElement.expiryCheck ? '✓ 有效' : '✗ 过期'} │ ${fiveElement.expiryCheck ? chalk.green('通过') : chalk.red('拦截')} │`);
  console.log('├─────────────────────┼──────────┼────────────┤');
  console.log(`│ ${chalk.bold('RFID信息一致性')}   │ ${fiveElement.rfidMatch ? '✓ 一致' : '✗ 不一致'} │ ${fiveElement.rfidMatch ? chalk.green('通过') : chalk.yellow('警告')} │`);
  console.log('└─────────────────────┴──────────┴────────────┘');
}

function printReport(report: VerificationReport, alertMode: boolean): void {
  console.log(chalk.bold.cyan('\n=== 输血五核验报告 ===\n'));

  const { summary, results } = report;

  console.log(chalk.bold('汇总统计:'));
  console.log(`  总核验数: ${chalk.bold(summary.total.toString())}`);
  console.log(`  通过: ${chalk.green(summary.passed.toString())}`);
  console.log(`  拦截: ${chalk.red(summary.blocked.toString())}`);
  console.log(`  通过率: ${chalk.bold(summary.passRate)}`);

  console.log(chalk.bold('\n详细结果:'));

  results.forEach((result, index) => {
    if (alertMode && !result.passed) {
      console.log(chalk.bgRed.white(`\n⚠️  拦截告警 #${index + 1}`));
      printFiveElementTable(result);

      if (result.errors.length > 0) {
        console.log(chalk.red('错误:'));
        result.errors.forEach(err => console.log(chalk.red(`  - ${err}`)));
      }
      if (result.warnings.length > 0) {
        console.log(chalk.yellow('警告:'));
        result.warnings.forEach(warn => console.log(chalk.yellow(`  - ${warn}`)));
      }
    } else {
      const status = result.passed ? chalk.green('✓ 通过') : chalk.red('✗ 拦截');
      console.log(`${result.bloodBagId} | ${result.patientId} | ${status}`);
    }
  });

  // Print all results in table mode for non-alert
  if (!alertMode) {
    console.log(chalk.bold('\n完整核验表格:'));
    console.log('┌────────────┬────────────┬──────────┬──────────┬──────────┬──────────┬──────────┬────────┐');
    console.log('│ 血袋编号   │ 患者ID     │ 血型     │ 配血     │ 血量     │ 有效期   │ RFID    │ 结果   │');
    console.log('├────────────┼────────────┼──────────┼──────────┼──────────┼──────────┼──────────┼────────┤');

    results.forEach(r => {
      const fe = r.fiveElement;
      const status = r.passed ? '通过' : '拦截';
      const statusColor = r.passed ? chalk.green(status) : chalk.red(status);
      console.log(`│ ${r.bloodBagId.padEnd(10)} │ ${r.patientId.padEnd(10)} │ ${fe.bloodTypeMatch ? '✓' : '✗'}     │ ${fe.crossMatchResult ? '✓' : '✗'}     │ ${fe.volumeMatch ? '✓' : '✗'}     │ ${fe.expiryCheck ? '✓' : '✗'}     │ ${fe.rfidMatch ? '✓' : '✗'}     │ ${statusColor} │`);
    });
    console.log('└────────────┴────────────┴──────────┴──────────┴──────────┴──────────┴──────────┴────────┘');
  }
}

program
  .name('blood-report')
  .description('输血五核验 CLI 报告工具')
  .version('1.0.0')
  .requiredOption('-i, --input <file>', '核验结果 JSON 文件路径')
  .option('-f, --format <type>', '输出格式 (table/json)', 'table')
  .option('-a, --alert', '告警模式 - 高亮拦截项', false)
  .action((options) => {
    const data = loadJsonFile(options.input);

    if (options.format === 'json') {
      console.log(JSON.stringify(data, null, 2));
    } else {
      printReport(data as VerificationReport, options.alert);
    }
  });

program.parse();