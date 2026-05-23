#!/usr/bin/env node
"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
const commander_1 = require("commander");
const chalk_1 = __importDefault(require("chalk"));
const fs = __importStar(require("fs"));
const path = __importStar(require("path"));
function loadJsonFile(filePath) {
    try {
        const absolutePath = path.resolve(filePath);
        const content = fs.readFileSync(absolutePath, 'utf-8');
        return JSON.parse(content);
    }
    catch (error) {
        console.error(chalk_1.default.red(`Error loading file ${filePath}: ${error}`));
        process.exit(1);
    }
}
function printFiveElementTable(result) {
    const { fiveElement, bloodBagId, patientId } = result;
    console.log(chalk_1.default.bold(`\n血袋: ${bloodBagId} | 患者: ${patientId}`));
    console.log('+---------------------+----------+------------+');
    console.log('| 核验项              | 结果     | 状态       |');
    console.log('+---------------------+----------+------------+');
    console.log('| 血袋血型 vs 患者血型 | ' + (fiveElement.bloodTypeMatch ? '通过' : '不匹配') + '     | ' + (fiveElement.bloodTypeMatch ? '通过' : '拦截') + ' |');
    console.log('| 交叉配血结果       | ' + (fiveElement.crossMatchResult ? '相容' : '不相容') + '     | ' + (fiveElement.crossMatchResult ? '通过' : '拦截') + ' |');
    console.log('| 血量核对          | ' + (fiveElement.volumeMatch ? '符合' : '不符合') + '     | ' + (fiveElement.volumeMatch ? '通过' : '警告') + ' |');
    console.log('| 有效期核对        | ' + (fiveElement.expiryCheck ? '有效' : '过期') + '     | ' + (fiveElement.expiryCheck ? '通过' : '拦截') + ' |');
    console.log('| RFID信息一致性   | ' + (fiveElement.rfidMatch ? '一致' : '不一致') + '     | ' + (fiveElement.rfidMatch ? '通过' : '警告') + ' |');
    console.log('+---------------------+----------+------------+');
}
function printReport(report, alertMode) {
    console.log('\n=== 输血五核验报告 ===\n');
    const { summary, results } = report;
    console.log('汇总统计:');
    console.log('  总核验数: ' + summary.total);
    console.log('  通过: ' + summary.passed);
    console.log('  拦截: ' + summary.blocked);
    console.log('  通过率: ' + summary.passRate);
    console.log('\n详细结果:');
    results.forEach((result, index) => {
        if (alertMode && !result.passed) {
            console.log('\n!! 拦截告警 #' + (index + 1));
            printFiveElementTable(result);
            if (result.errors.length > 0) {
                console.log('错误:');
                result.errors.forEach((err) => console.log('  - ' + err));
            }
            if (result.warnings.length > 0) {
                console.log('警告:');
                result.warnings.forEach((warn) => console.log('  - ' + warn));
            }
        }
        else {
            const status = result.passed ? '通过' : '拦截';
            console.log(result.bloodBagId + ' | ' + result.patientId + ' | ' + status);
        }
    });
}
commander_1.program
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
    }
    else {
        printReport(data, options.alert);
    }
});
commander_1.program.parse();
//# sourceMappingURL=cli.js.map