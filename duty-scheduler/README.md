# 值班排班程序 (duty-scheduler)

根据 YAML 配置自动生成公平的值班表，并导出 CSV。

## 功能（MVP）

- 按天排班，每天可配置 1 个或多个班次
- 人员请假（不可用日期）
- 连续值班天数上限
- 每人每月值班上限
- 按权重均衡分配（权重越大，分配越多）
- 导出 `schedule.csv`（日历表）和 `summary.csv`（统计）

## 安装

```bash
cd duty-scheduler
pip install -r requirements.txt
```

## 使用

```bash
cp config.example.yaml config.yaml
# 编辑 config.yaml：人员名单、日期、规则

python -m duty_scheduler generate -c config.yaml -o output
```

输出：

- `output/schedule.csv` — 每日值班人
- `output/summary.csv` — 每人总次数、周末/节假日次数

## 配置说明

| 字段 | 说明 |
|------|------|
| `team[].name` | 姓名 |
| `team[].weight` | 权重，默认 1；大于 1 会相对多排 |
| `team[].unavailable` | 不能值班日期列表 |
| `schedule.start` / `end` | 排班起止日期 |
| `rules.max_consecutive` | 最多连续值班天数 |
| `rules.max_per_person_per_month` | 每人每月上限（可选） |
| `holidays` | 节假日标记（仅影响 CSV 列，不改变算法） |
| `seed` | 随机种子，相同配置可复现结果 |

## 排班失败时

若某天无人可选，程序会报错。可尝试：增加人手、放宽 `max_consecutive`、提高 `max_per_person_per_month`、减少不可用日期。

## 测试

```bash
cd duty-scheduler
pytest -q
```
