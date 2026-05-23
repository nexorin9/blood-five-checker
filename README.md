# Blood Five Checker - 输血五核验自动化系统

## 项目简介

输血五核验自动化系统 — 用 RFID 批量读取血袋信息，规则引擎自动核对五要素（血袋血型、患者血型、交叉配血、血量、有效期），异常时语音+视觉拦截，输出核验日志和拦截记录。

## 功能特性

- **五要素自动核验**：血袋血型 vs 患者血型、交叉配血结果、血量核对、有效期核对、RFID 信息一致性
- **批量扫描支持**：模拟 RFID 批量读取血袋信息
- **异常实时拦截**：语音+视觉告警，致命风险立即拦截
- **差异台账导出**：CSV 格式核验记录，支持追溯
- **可视化报告**：HTML 页面展示核验结果、科室统计

## 技术栈

- **Python**：核心引擎、规则引擎、数据模拟
- **Node.js/TypeScript**：CLI 报告工具

## 目录结构

```
blood-five-checker/
├── src/                    # Python 核心代码
│   └── blood_checker/     # 核心模块
├── data/                   # 测试数据
├── tests/                  # Python 测试
├── bin/                    # TypeScript CLI 入口
├── tsrc/                   # TypeScript 源码
└── ttests/                 # TypeScript 测试
```

## 使用方法

### Python 环境

```bash
pip install -r requirements.txt
```

### 批量核验

```bash
python -m blood_checker.cli --scan-file data/blood_units.json --output results.json
```

### TypeScript CLI 报告

```bash
ts-node bin/cli.ts --input results.json --format html
```

## 适用场景

- 输血科血袋核验
- 护士站输血前核查
- 医院输血管理追溯

## License

MIT

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |