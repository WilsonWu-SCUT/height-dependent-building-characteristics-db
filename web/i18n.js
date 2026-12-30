export const language = new URL(location.href).searchParams.get('lang') === 'zh' ? 'zh' : 'en';
export const locale = language === 'zh' ? 'zh-CN' : 'en-US';
const strings = {
  "联系方式": "Contact",
  "吴梓楠": "Zi-Nan WU",
  "下载 SQLite（.zip）": "Download SQLite (.zip)",
  "建筑沿高特征数据库": "Height-Dependent Building DB",
  "结构特征": "STRUCTURAL CHARACTERISTICS",
  "建筑高度": "Building height",
  "地上层数": "Above-ground storeys",
  "结构体系": "Structural system",
  "结构自振周期": "Structural natural periods",
  "模型总质量": "Model mass",
  "一阶扭转周期": "First torsional period",
  "结构自振周期由模态分析得到，为未折减值。": "Structural natural periods are obtained from modal analysis before period reduction.",
  "BUILDING EXPLORER / DBE": "BUILDING EXPLORER / DBE",
  "DBE 弹性响应": "DBE ELASTIC RESPONSE",
  "DBE 层间位移角沿高分布": "Interstorey drift profile · DBE",
  "X/Y 方向": "X/Y directions",
  "DBE 输入反应谱": "DBE input spectrum",
  "精细模型楼层响应 · DBE": "Refined-model storey responses · DBE",
  "DBE · X/Y 方向": "DBE · X/Y directions",
  "逐栋浏览600栋高层建筑的模型图片、基本信息、材料用量、模态、输入反应谱与精细模型地震响应。": "Explore 600 tall buildings: structural images, building properties, material quantities, modes, input spectra and refined-model seismic responses.",
  "高层建筑沿高结构特征数据库 · Building Explorer": "Building Explorer | Tall Building Database of Height-Dependent Structural Characteristics",
  "高层建筑沿高结构特征数据库": "Tall Building Database of Height-Dependent Structural Characteristics",
  "GitHub 数据与代码": "Data & code on GitHub",
  "建筑目录": "Building catalog",
  "建筑目录 600": "Building catalog 600",
  "住宅 345 栋 · 办公楼 255 栋": "345 residential · 255 office buildings",
  "搜索建筑编号": "Search building ID",
  "如 TB0578": "e.g. TB0578",
  "建筑功能": "Occupancy",
  "全部建筑": "All buildings",
  "住宅": "Residential",
  "办公楼": "Office",
  "正在读取目录": "Loading catalog…",
  "高度 / 层数": "Height / storeys",
  "选择建筑": "Select a building",
  "栋建筑": "buildings",
  "个楼层": "storeys",
  "公开数据以建筑与楼层为单位。": "Building- and storey-level public data.",
  "正在读取建筑数据…": "Loading building data…",
  "BUILDING EXPLORER / 建筑档案": "BUILDING EXPLORER / MODEL PROFILE",
  "下载本栋数据": "Download building data",
  "数据页面": "Data pages",
  "概览": "Overview",
  "材料用量": "Materials",
  "输入反应谱": "Input spectrum",
  "楼层响应": "Responses",
  "模态数据": "Modes",
  "建筑示意图": "Building illustration",
  "轴测视图": "Axonometric view",
  "梁": "Beams",
  "柱": "Columns",
  "墙": "Walls",
  "连梁": "Coupling beams",
  "斜撑": "Braces",
  "层间位移角沿高分布": "Interstorey drift profile",
  "X 方向": "X direction",
  "Y 方向": "Y direction",
  "整栋材料用量概览": "Building material inventory",
  "查看逐层数据": "View storey data",
  "整栋材料用量": "Building material quantities",
  "下载材料 JSON": "Download materials JSON",
  "逐层材料用量": "Storey material quantities",
  "下载谱数据": "Download spectrum JSON",
  "精细模型楼层响应": "Refined-model storey responses",
  "下载响应 JSON": "Download responses JSON",
  "响应量": "Response quantity",
  "层间位移角 IDR（%）": "Interstorey drift ratio, IDR (%)",
  "楼层加速度（m/s²）": "Floor acceleration (m/s²)",
  "显示方向": "Direction",
  "X 与 Y": "X and Y",
  "仅 X": "X only",
  "仅 Y": "Y only",
  "楼层响应数值": "Storey response values",
  "模态周期与质量参与系数": "Modal periods and mass participation",
  "质量参与系数在页面中以百分数显示，数据按 0–1 比例保存。振型方向角相对于 X 轴。": "Mass participation is shown as a percentage; Stored values use fractions from 0 to 1. Modal direction angles are measured from the X axis.",
  "周期折减系数的用途": "Uses of period reduction factors",
  "参考周期折减系数用于确定结构的参考折减周期。": "The reference period reduction factor determines the reference reduced modal period.",
  "响应计算周期折减系数用于确定 DBE 反应谱计算采用的模态周期；系数为 1 时采用未折减的结构自振周期。": "The response calculation period reduction factor determines the modal period used in the DBE response-spectrum calculation. A factor of 1 uses the unreduced structural natural period.",
  "字段定义与数据许可": "Field definitions & license",
  "低型钢组": "Low-steel group",
  "中型钢组": "Intermediate-steel group",
  "高型钢组": "High-steel group",
  "一阶平动模态（较长周期）": "First-order translation (longer period)",
  "一阶平动模态（较短周期）": "First-order translation (shorter period)",
  "二阶平动模态（对应较长周期主模态）": "Second-order translation paired with the longer-period mode",
  "二阶平动模态（对应较短周期主模态）": "Second-order translation paired with the shorter-period mode",
  "一阶扭转": "First torsion",
  "混凝土体积": "Concrete volume",
  "钢筋质量": "Reinforcement mass",
  "型钢质量": "Structural-steel mass",
  "没有符合条件的建筑。": "No buildings match your filters.",
  "选择": "Select",
  "层": "storeys",
  "楼层": "Storey",
  "标高": "Elevation",
  "层间位移角（%）": "Interstorey drift ratio (%)",
  "相对基底标高（m）": "Elevation above base (m)",
  "一阶平动周期（较长）": "First-order translational period (longer)",
  "一阶平动周期（较短）": "First-order translational period (shorter)",
  "基本风压": "Basic wind pressure",
  "YC · 单位面积混凝土量": "YC · Concrete volume per floor area",
  "YR · 钢筋相关用量指标": "YR · Reinforcement-related quantity index",
  "YS · 独立型钢用量指标": "YS · Separate structural-steel quantity index",
  "钢材构成类别": "Steel composition class",
  "当前型钢质量占比": "Structural-steel mass fraction",
  "楼层编号": "Storey number",
  "楼面面积（m²）": "Floor area (m²)",
  "混凝土（m³）": "Concrete (m³)",
  "钢筋（kg）": "Reinforcement (kg)",
  "型钢（kg）": "Structural steel (kg)",
  "谱平台系数 αmax": "Spectrum plateau coefficient αmax",
  "特征周期 Tg": "Characteristic period Tg",
  "阻尼比": "Damping ratio",
  "周期 T（s）": "Period T (s)",
  "谱加速度 Sa（m/s²）": "Spectral acceleration Sa (m/s²)",
  "标高（m）": "Elevation (m)",
  "模态角色": "Mode role",
  "模态序号": "Mode number",
  "结构自振周期（s）": "Structural natural period (s)",
  "X 质量参与（%）": "X mass participation (%)",
  "Y 质量参与（%）": "Y mass participation (%)",
  "振型方向角（°）": "Modal direction angle (°)",
  "参考周期折减系数": "Reference period reduction factor",
  "参考折减周期（s）": "Reference reduced period (s)",
  "响应计算周期折减系数": "Response calculation period reduction factor",
  "响应计算周期（s）": "Response calculation period (s)",
  "建筑数据未能读取": "Building data could not be loaded",
  "目录未能读取": "The catalog could not be loaded",
  "设防烈度": "Design intensity",
  "DBE 地面加速度": "DBE ground acceleration",
  "匿名结构轴测图": "Anonymous structural axonometric view",
  "无法读取数据": "Unable to load data",
  "请刷新页面重试。": "Please refresh the page and try again.",
  "目录读取失败": "Unable to load the catalog",
  "请通过网站地址或本地网页服务打开。": "Please open the website using its URL or a local web server.",
  "剪力墙结构": "Shear wall (SW)",
  "框筒结构": "Framed tube (FT)",
  "框剪结构": "Frame–shear wall (FSW)",
  "DBE 反应谱": "DBE INPUT SPECTRUM"
};
export const t = message => language === 'en' ? (strings[message] ?? message) : message;

export function localizeDocument() {
  document.documentElement.lang = language === 'zh' ? 'zh-CN' : 'en';
  if (language === 'zh') {
    const reverse = new Map(Object.entries(strings).map(([zh, en]) => [en, zh]));
    const walker = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      if (['SCRIPT', 'STYLE'].includes(node.parentElement?.tagName)) continue;
      const key = node.textContent.trim();
      if (reverse.has(key)) node.textContent = node.textContent.replace(key, reverse.get(key));
    }
    for (const el of document.querySelectorAll('[placeholder], [aria-label], meta[name="description"]')) {
      for (const attr of ['placeholder', 'aria-label', 'content']) {
        const value = el.getAttribute(attr);
        if (reverse.has(value)) el.setAttribute(attr, reverse.get(value));
      }
    }
  }
  const button = document.getElementById('language-toggle');
  button.textContent = language === 'en' ? '中文' : 'English';
  button.setAttribute('aria-label', language === 'en' ? 'Switch to Chinese' : 'Switch to English');
  button.addEventListener('click', () => {
    const url = new URL(location.href);
    if (language === 'en') url.searchParams.set('lang', 'zh');
    else url.searchParams.delete('lang');
    location.assign(url.href);
  });
}
