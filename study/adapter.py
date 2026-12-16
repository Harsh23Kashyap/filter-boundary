"""Extract unchanged pipeline expressions; keep integration repairs in a separate arm."""
import ast,copy
from pathlib import Path
import pandas as pd


def target(node,name):
 return isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets)


def complete_indicator_groups(df,out,key):
 keys=df[[key]].drop_duplicates()
 result=keys.merge(out,on=key,how='left',validate='one_to_one')
 for col in out.columns:
  if col!=key:result[col]=result[col].fillna(False).astype(bool)
 return result[out.columns]


class Generation(ast.NodeTransformer):
 def __init__(self,rows,seed):self.rows=rows;self.seed=seed
 def visit_If(self,node):
  if isinstance(node.test,ast.Call) and ast.unparse(node.test.func)=='os.path.exists':return [v for n in node.orelse if (v:=self.visit(n)) is not None]
  return self.generic_visit(node)
 def visit_Expr(self,node):
  if isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute) and node.value.func.attr=='to_parquet':return None
  return self.generic_visit(node)
 def visit_Call(self,node):
  self.generic_visit(node)
  if isinstance(node.func,ast.Name) and node.func.id=='generate':
   for kw in node.keywords:
    if kw.arg=='rows':kw.value=ast.Constant(self.rows)
    if kw.arg=='seed':kw.value=ast.Constant(self.seed)
  return node


class IntegrationRepair(ast.NodeTransformer):
 def __init__(self,name):self.name=name
 def visit_Assign(self,node):
  if self.name=='Ada1_4' and target(node,'out_pre') and isinstance(node.value,ast.Subscript) and isinstance(node.value.value,ast.Name) and node.value.value.id=='out_pre':return None
  self.generic_visit(node)
  if self.name.startswith(('Chicago_','Flaredown1_')) and target(node,'out_pre') and isinstance(node.value,ast.Call):
   key='Titles' if self.name.startswith('Chicago_') else 'user_id'
   node.value=ast.Call(func=ast.Name(id='complete_indicator_groups',ctx=ast.Load()),args=[ast.Name(id='df',ctx=ast.Load()),node.value,ast.Constant(key)],keywords=[])
  return node
 def visit_Call(self,node):
  self.generic_visit(node)
  if self.name.startswith('20Nov_') and isinstance(node.func,ast.Attribute) and node.func.attr=='merge' and isinstance(node.func.value,ast.Name) and node.func.value.id=='df_pre':node.func.value.id='df'
  return node


def module(nodes):return ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[]))


def split(path,rows,seed):
 tree=ast.parse(Path(path).read_text());body=tree.body
 a=next(i for i,n in enumerate(body) if target(n,'t0'))
 b=next(i for i,n in enumerate(body) if target(n,'runtime'))
 c=next(i for i,n in enumerate(body) if target(n,'t0_pre'))
 d=next(i for i,n in enumerate(body) if target(n,'runtime_pre'))
 setup=ast.fix_missing_locations(Generation(rows,seed).visit(module(copy.deepcopy(body[:a]))))
 before=module(copy.deepcopy(body[a+1:b]));after=module(copy.deepcopy(body[c+1:d]))
 output='filtered_pre' if any(target(n,'filtered_pre') for n in body[c+1:d]) else 'out_pre'
 repaired=module(IntegrationRepair(Path(path).stem).visit(copy.deepcopy(after)).body)
 return setup,before,after,repaired,output


def execute(tree,env):exec(compile(tree,'<pinned-pipeline-adapter>','exec'),env)
